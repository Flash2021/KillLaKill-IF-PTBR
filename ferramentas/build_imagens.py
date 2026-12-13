r"""Gera as imagens do instalador a partir das artes do próprio jogo (originais em backup\tex não são usados:
lê direto do jogo, layout_tex, que não tem texto traduzido nesses recortes).
 - wizard.bmp: personagens da arte de título do modo evento (painel lateral, proporção 164x314)
 - wizard_pequena.bmp: kanji 異布 do logo (canto superior direito)"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tex import Mtex, JOGO
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(P, 'instalador', 'imagens'); os.makedirs(D, exist_ok=True)
L = os.path.join(JOGO, 'layout_tex')
arte = Mtex(os.path.join(L, 'mtex_Event_Title.mtex')).recorte('PIC_EVO_TITLE_00').convert('RGB')
W, H = 410, 785
larg = round(arte.height * W / H)                       # recorte na proporção do painel
x0 = 120
arte.crop((x0, 0, x0 + larg, arte.height)).resize((W, H), Image.LANCZOS).save(os.path.join(D, 'wizard.bmp'))
logo = Mtex(os.path.join(L, 'mtex_TitleLayout.mtex')).recorte('PIC_LOGO_00_00')
kanji = logo.crop((1060, 50, 1590, 410))
lado = max(kanji.size) + 40
peq = Image.new('RGB', (lado, lado), (255, 255, 255))
peq.paste(kanji, ((lado - kanji.width) // 2, (lado - kanji.height) // 2), kanji)
peq.resize((138, 138), Image.LANCZOS).save(os.path.join(D, 'wizard_pequena.bmp'))
print('ok')
