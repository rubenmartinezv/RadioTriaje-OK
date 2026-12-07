"""Entrenamiento de RadioTriaje-AI (DenseNet-121, transfer learning) para NEUMONÍA vs NORMAL.

Pensado para Google Colab con GPU (Entorno de ejecución → Cambiar tipo → GPU T4).
Dataset: "Chest X-Ray Images (Pneumonia)", Kermany et al. (Kaggle, licencia CC BY 4.0).

Uso:
    python train.py                 # descarga el dataset con kagglehub y entrena
    python train.py --data RUTA     # si ya tienes el dataset descomprimido
    python train.py --epochs 3      # menos épocas

Salida: carpeta salida/ y salida/radiotriaje_entrega.zip con
    models/radiotriaje_densenet121.pt   (modelo + metadatos)
    docs/resultados/metrics.json, matriz_confusion.png, curvas_entrenamiento.png
    data/samples/                       (8 radiografías de test para la demo)
"""

import argparse
import copy
import json
import random
import shutil
import time
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from sklearn.metrics import confusion_matrix, roc_auc_score  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from torch.utils.data import DataLoader, Subset  # noqa: E402
from torchvision import datasets, models, transforms  # noqa: E402

SEED = 42
IMG_SIZE = 224
MEAN, STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]


def fijar_semilla(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def localizar_dataset(base: Path) -> Path:
    """Busca la carpeta que contiene train/ y test/ con NORMAL y PNEUMONIA."""
    for train in sorted(Path(base).rglob("train")):
        if "__MACOSX" in str(train):
            continue
        test = train.parent / "test"
        if all((d / c).is_dir() for d in (train, test) for c in ("NORMAL", "PNEUMONIA")):
            return train.parent
    raise FileNotFoundError(f"No encuentro train/ y test/ con NORMAL y PNEUMONIA dentro de {base}")


def descargar_dataset() -> Path:
    import kagglehub

    print("Descargando dataset de Kaggle (≈1,2 GB)…")
    return Path(kagglehub.dataset_download("paultimothymooney/chest-xray-pneumonia"))


def transformaciones():
    entrenamiento = transforms.Compose([
        transforms.Grayscale(num_output_channels=3),
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.RandomRotation(7),
        transforms.RandomAffine(degrees=0, translate=(0.05, 0.05), scale=(0.95, 1.05)),
        transforms.ColorJitter(brightness=0.1, contrast=0.1),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])
    evaluacion = transforms.Compose([
        transforms.Grayscale(num_output_channels=3),
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])
    return entrenamiento, evaluacion


def crear_modelo(num_clases: int) -> nn.Module:
    modelo = models.densenet121(weights=models.DenseNet121_Weights.IMAGENET1K_V1)
    modelo.classifier = nn.Linear(modelo.classifier.in_features, num_clases)
    return modelo


@torch.no_grad()
def predecir(modelo, loader, dispositivo, idx_pos):
    modelo.eval()
    probs, etiquetas = [], []
    for x, y in loader:
        salida = torch.softmax(modelo(x.to(dispositivo)), dim=1)[:, idx_pos]
        probs.append(salida.cpu())
        etiquetas.append(y)
    return torch.cat(probs).numpy(), torch.cat(etiquetas).numpy()


def metricas(probs, etiquetas, idx_pos, umbral=0.5) -> dict:
    y_true = (etiquetas == idx_pos).astype(int)
    y_pred = (probs >= umbral).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "accuracy": float((tp + tn) / len(y_true)),
        "sensibilidad": float(tp / (tp + fn)) if tp + fn else 0.0,
        "especificidad": float(tn / (tn + fp)) if tn + fp else 0.0,
        "precision": float(tp / (tp + fp)) if tp + fp else 0.0,
        "auc_roc": float(roc_auc_score(y_true, probs)),
        "matriz_confusion": [[int(tn), int(fp)], [int(fn), int(tp)]],
        "umbral": float(umbral),
        "n": int(len(y_true)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=None, help="Carpeta del dataset ya descargado")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--salida", type=Path, default=Path("salida"))
    args, _ = parser.parse_known_args()  # parse_known_args: compatible con Jupyter/Colab

    fijar_semilla()
    dispositivo = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Dispositivo: {dispositivo}")
    if dispositivo.type == "cpu":
        print("AVISO: sin GPU será muy lento. En Colab: Entorno de ejecución → Cambiar tipo → GPU T4.")

    raiz = localizar_dataset(args.data or descargar_dataset())
    print(f"Dataset en: {raiz}")
    t_ent, t_eval = transformaciones()

    # El val/ original solo tiene 16 imágenes: separamos un 10 % estratificado de train.
    base_ent = datasets.ImageFolder(raiz / "train", transform=t_ent)
    base_val = datasets.ImageFolder(raiz / "train", transform=t_eval)
    test_ds = datasets.ImageFolder(raiz / "test", transform=t_eval)
    clases = base_ent.classes  # ['NORMAL', 'PNEUMONIA']
    idx_pos = clases.index("PNEUMONIA")
    indices = np.arange(len(base_ent))
    i_ent, i_val = train_test_split(indices, test_size=0.10, stratify=base_ent.targets, random_state=SEED)
    ent_ds, val_ds = Subset(base_ent, i_ent), Subset(base_val, i_val)

    objetivos = np.array(base_ent.targets)[i_ent]
    conteo = np.bincount(objetivos, minlength=len(clases))
    pesos = torch.tensor(len(objetivos) / (len(clases) * conteo), dtype=torch.float32)
    print(f"Clases: {clases} · imágenes por clase (train): {conteo.tolist()} · pesos: {pesos.tolist()}")

    kw = dict(batch_size=args.batch, num_workers=2, pin_memory=dispositivo.type == "cuda")
    ent_loader = DataLoader(ent_ds, shuffle=True, **kw)
    val_loader = DataLoader(val_ds, shuffle=False, **kw)
    test_loader = DataLoader(test_ds, shuffle=False, **kw)

    modelo = crear_modelo(len(clases)).to(dispositivo)
    criterio = nn.CrossEntropyLoss(weight=pesos.to(dispositivo))  # compensa el desbalance
    optimizador = torch.optim.Adam(modelo.parameters(), lr=args.lr)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizador, mode="max", factor=0.5, patience=1)

    historial, mejor_auc, mejor_estado = [], -1.0, None
    for epoca in range(1, args.epochs + 1):
        inicio = time.time()
        modelo.train()
        perdida_total = 0.0
        for x, y in ent_loader:
            x, y = x.to(dispositivo), y.to(dispositivo)
            optimizador.zero_grad()
            perdida = criterio(modelo(x), y)
            perdida.backward()
            optimizador.step()
            perdida_total += perdida.item() * x.size(0)

        probs, etiquetas = predecir(modelo, val_loader, dispositivo, idx_pos)
        m_val = metricas(probs, etiquetas, idx_pos)
        scheduler.step(m_val["auc_roc"])
        fila = {
            "epoca": epoca,
            "perdida_entrenamiento": perdida_total / len(ent_ds),
            "val_accuracy": m_val["accuracy"],
            "val_auc": m_val["auc_roc"],
            "segundos": round(time.time() - inicio, 1),
        }
        historial.append(fila)
        print(f"Época {epoca}/{args.epochs} · pérdida {fila['perdida_entrenamiento']:.4f} · "
              f"val acc {fila['val_accuracy']:.3f} · val AUC {fila['val_auc']:.3f} · {fila['segundos']} s")
        if m_val["auc_roc"] > mejor_auc:
            mejor_auc = m_val["auc_roc"]
            mejor_estado = copy.deepcopy({k: v.cpu() for k, v in modelo.state_dict().items()})

    # Evaluación final en test con el mejor modelo
    modelo.load_state_dict(mejor_estado)
    probs, etiquetas = predecir(modelo, test_loader, dispositivo, idx_pos)
    m_test = metricas(probs, etiquetas, idx_pos, umbral=0.5)
    m_test_critico = metricas(probs, etiquetas, idx_pos, umbral=0.8)
    print("\nTEST (umbral 0,5):", json.dumps({k: v for k, v in m_test.items()}, indent=2))

    # ---- Guardado ----
    salida = args.salida
    if salida.exists():
        shutil.rmtree(salida)
    d_modelo, d_res, d_muestras = salida / "models", salida / "docs" / "resultados", salida / "data" / "samples"
    for d in (d_modelo, d_res, d_muestras):
        d.mkdir(parents=True)

    version = f"densenet121-neumonia-{date.today().isoformat()}"
    resumen = {
        "version": version,
        "dataset": "Chest X-Ray Images (Pneumonia) - Kermany et al. - CC BY 4.0",
        "clases": clases,
        "imagenes": {"entrenamiento": len(ent_ds), "validacion": len(val_ds), "test": len(test_ds)},
        "hiperparametros": {"epocas": args.epochs, "batch": args.batch, "lr": args.lr, "img_size": IMG_SIZE},
        "test_umbral_0_5": m_test,
        "test_umbral_0_8": m_test_critico,
        "historial": historial,
    }
    torch.save(
        {
            "state_dict": mejor_estado,
            "classes": clases,
            "arch": "densenet121",
            "img_size": IMG_SIZE,
            "version": version,
            "metrics": {k: m_test[k] for k in ("accuracy", "sensibilidad", "especificidad", "auc_roc")},
        },
        d_modelo / "radiotriaje_densenet121.pt",
    )
    (d_res / "metrics.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False))

    # Gráficas
    ep = [h["epoca"] for h in historial]
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].plot(ep, [h["perdida_entrenamiento"] for h in historial], marker="o")
    ax[0].set(title="Pérdida de entrenamiento", xlabel="Época")
    ax[1].plot(ep, [h["val_accuracy"] for h in historial], marker="o", label="Accuracy")
    ax[1].plot(ep, [h["val_auc"] for h in historial], marker="o", label="AUC")
    ax[1].set(title="Validación", xlabel="Época", ylim=(0.5, 1.0))
    ax[1].legend()
    fig.tight_layout()
    fig.savefig(d_res / "curvas_entrenamiento.png", dpi=120)

    mc = np.array(m_test["matriz_confusion"])
    fig, ax = plt.subplots(figsize=(4.5, 4))
    ax.imshow(mc, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, mc[i, j], ha="center", va="center", fontsize=14)
    ax.set_xticks([0, 1], ["Normal", "Neumonía"])
    ax.set_yticks([0, 1], ["Normal", "Neumonía"])
    ax.set(xlabel="Predicción", ylabel="Real", title="Matriz de confusión (test)")
    fig.tight_layout()
    fig.savefig(d_res / "matriz_confusion.png", dpi=120)

    # Muestras de test para la demo
    for clase, prefijo in (("NORMAL", "normal"), ("PNEUMONIA", "neumonia")):
        ficheros = sorted((raiz / "test" / clase).glob("*.jpeg"))
        random.Random(SEED).shuffle(ficheros)
        for i, f in enumerate(ficheros[:4], 1):
            shutil.copy(f, d_muestras / f"{prefijo}_{i}.jpeg")

    zip_path = shutil.make_archive("radiotriaje_entrega", "zip", root_dir=salida)
    print(f"\nListo. Descarga: {zip_path}")


if __name__ == "__main__":
    main()
