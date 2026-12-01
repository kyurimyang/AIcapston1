"""합성 현장 조건 (품질 검사 기준 확인·평가용). 강도는 긴 변 768px(앱이 보내는 크기) 기준이다."""
import numpy as np
from PIL import Image, ImageFilter


def dark(im: Image.Image, k: float, seed: int = 0) -> Image.Image:
    """밝기 ×k + 어두운 곳의 센서 노이즈(표준편차 3)."""
    a = np.asarray(im, dtype=np.float32) * k
    a += np.random.default_rng(seed).normal(0, 3, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def blur(im: Image.Image, sigma: float) -> Image.Image:
    """가우시안 흐림. sigma는 긴 변 768px 기준 픽셀이라 원본 해상도에 맞춰 키운다."""
    return im.filter(ImageFilter.GaussianBlur(sigma * max(im.size) / 768))


STRESS = {
    "저조도×0.25": lambda im: dark(im, 0.25),
    "저조도×0.10": lambda im: dark(im, 0.10),
    "흐림σ4": lambda im: blur(im, 4),
    "흐림σ10": lambda im: blur(im, 10),
}
