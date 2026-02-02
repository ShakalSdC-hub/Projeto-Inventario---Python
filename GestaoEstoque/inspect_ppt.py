from pptx import Presentation
import os

BASE_DIR = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados"
f = "INV_122025.pptx"
path = os.path.join(BASE_DIR, f)

print(f"Lendo PPTX: {f}\n")

try:
    prs = Presentation(path)
    for i, slide in enumerate(prs.slides):
        print(f"--- Slide {i+1} ---")
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                print(shape.text)
        print("\n")
except Exception as e:
    print(f"Erro ao ler PPTX: {e}")
