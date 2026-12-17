"""Demo Gradio untuk Penyelarasan Warna dan Perbaikan Citra Malam Hari.

Jalankan lokal: pip install -r requirements.txt && python app.py  (buka http://127.0.0.1:7860)
Deploy: unggah isi folder app/ ke Hugging Face Spaces (SDK Gradio).

Metode terbaik kelompok: Zero-DCE (Pretrained, 8 iterasi kurva Light-Enhancement).
"""
from __future__ import annotations

import pathlib
import urllib.request

import cv2
import gradio as gr
import numpy as np
import torch
import torch.nn as nn

MODE = "gambar_gambar"
JUDUL = "Penyelarasan Warna dan Perbaikan Citra Malam Hari"
KETERANGAN = (
    "Unggah foto gelap, tampilkan hasil perbaikan berdampingan dengan aslinya "
    "(Metode terbaik: Zero-DCE Pretrained, 8 iterasi)."
)
FOLDER = pathlib.Path(__file__).parent
CONTOH = sorted(
    str(p)
    for p in (FOLDER / "contoh").glob("*")
    if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
)

URL_BOBOT = (
    "https://raw.githubusercontent.com/Li-Chongyi/Zero-DCE/master/"
    "Zero-DCE_code/snapshots/Epoch99.pth"
)
_MODEL = None


class EnhanceNetNoPool(nn.Module):
    """Arsitektur Zero-DCE (Guo et al., CVPR 2020) dengan 8 iterasi kurva."""

    def __init__(self):
        super().__init__()
        self.relu = nn.ReLU(inplace=True)
        n = 32
        self.e_conv1 = nn.Conv2d(3, n, 3, 1, 1, bias=True)
        self.e_conv2 = nn.Conv2d(n, n, 3, 1, 1, bias=True)
        self.e_conv3 = nn.Conv2d(n, n, 3, 1, 1, bias=True)
        self.e_conv4 = nn.Conv2d(n, n, 3, 1, 1, bias=True)
        self.e_conv5 = nn.Conv2d(n * 2, n, 3, 1, 1, bias=True)
        self.e_conv6 = nn.Conv2d(n * 2, n, 3, 1, 1, bias=True)
        self.e_conv7 = nn.Conv2d(n * 2, 24, 3, 1, 1, bias=True)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x1 = self.relu(self.e_conv1(x))
        x2 = self.relu(self.e_conv2(x1))
        x3 = self.relu(self.e_conv3(x2))
        x4 = self.relu(self.e_conv4(x3))
        x5 = self.relu(self.e_conv5(torch.cat([x3, x4], 1)))
        x6 = self.relu(self.e_conv6(torch.cat([x2, x5], 1)))
        x_r = torch.tanh(self.e_conv7(torch.cat([x1, x6], 1)))
        for r in torch.split(x_r, 3, dim=1):
            x = x + r * (torch.pow(x, 2) - x)
        return x


def _muat_model() -> EnhanceNetNoPool:
    global _MODEL
    if _MODEL is not None:
        return _MODEL
    path_bobot = FOLDER / "Epoch99.pth"
    if not path_bobot.is_file():
        path_bobot = pathlib.Path("/tmp/zero_dce_epoch99.pth")
        if not path_bobot.is_file():
            urllib.request.urlretrieve(URL_BOBOT, path_bobot)
    net = EnhanceNetNoPool()
    net.load_state_dict(torch.load(path_bobot, map_location="cpu", weights_only=True))
    net.eval()
    _MODEL = net
    return _MODEL


def proses(citra_bgr: np.ndarray) -> np.ndarray:
    """Perbaikan citra malam hari menggunakan Zero-DCE (8 iterasi)."""
    if citra_bgr.ndim == 2:
        citra_bgr = cv2.cvtColor(citra_bgr, cv2.COLOR_GRAY2BGR)
    elif citra_bgr.shape[2] == 4:
        citra_bgr = cv2.cvtColor(citra_bgr, cv2.COLOR_BGRA2BGR)

    h, w = citra_bgr.shape[:2]
    maks_sisi = 1024
    if max(h, w) > maks_sisi:
        skala = maks_sisi / max(h, w)
        citra_bgr = cv2.resize(
            citra_bgr,
            (int(round(w * skala)), int(round(h * skala))),
            interpolation=cv2.INTER_AREA,
        )

    citra_rgb = cv2.cvtColor(citra_bgr, cv2.COLOR_BGR2RGB)
    x = (
        torch.from_numpy(citra_rgb.astype(np.float32) / 255.0)
        .permute(2, 0, 1)
        .unsqueeze(0)
    )
    net = _muat_model()
    with torch.no_grad():
        hasil = net(x)
    hasil_rgb = hasil.squeeze(0).permute(1, 2, 0).clamp(0.0, 1.0).numpy()
    hasil_u8 = (hasil_rgb * 255.0).round().astype(np.uint8)
    return cv2.cvtColor(hasil_u8, cv2.COLOR_RGB2BGR)


def _rgb(bgr):
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def jalankan(citra_rgb):
    if citra_rgb is None:
        raise gr.Error("Unggah citra terlebih dahulu.")
    if citra_rgb.ndim == 2:
        citra_bgr = cv2.cvtColor(citra_rgb, cv2.COLOR_GRAY2BGR)
    elif citra_rgb.shape[2] == 4:
        citra_bgr = cv2.cvtColor(citra_rgb, cv2.COLOR_RGBA2BGR)
    else:
        citra_bgr = cv2.cvtColor(citra_rgb, cv2.COLOR_RGB2BGR)
    hasil = proses(citra_bgr)
    return _rgb(hasil)


with gr.Blocks(title=JUDUL) as demo:
    gr.Markdown(f"# {JUDUL}\n{KETERANGAN}")
    with gr.Row():
        masukan = gr.Image(label="Citra masukan", type="numpy")
        keluaran = gr.Image(label="Hasil")
    tombol = gr.Button("Proses", variant="primary")
    tombol.click(jalankan, masukan, keluaran)
    if CONTOH:
        gr.Examples(CONTOH, masukan)

if __name__ == "__main__":
    demo.launch()
