"""O título visível deve continuar correto quando a timeline inicia a cena."""
from html.parser import HTMLParser

import pytest

from hyperframes.compor import cena_numero


class Cartao(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parte = None
        self.textos = {}
        self.alvo = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("class") in ("nu-dig", "nu-suf"):
            self.parte = attrs["class"]
            self.textos[self.parte] = ""
            if self.parte == "nu-dig":
                self.alvo = attrs["data-alvo"]

    def handle_data(self, data):
        if self.parte:
            self.textos[self.parte] += data

    def handle_endtag(self, tag):
        if tag == "span":
            self.parte = None


@pytest.mark.parametrize("titulo", [
    "MANHÃ", "TARDE", "NOITE", "AMANHÃ", "CHUVA", "",
    "0", "0 mm", "35°", "21,5°C", "80%", "6h", "20 mm",
    "20–80 mm", "20 a 80 mm", "-2°C",
])
def test_titulo_preservado_antes_e_depois_da_animacao(titulo):
    html = cena_numero(
        {"ceu": "chuva", "dur": 5},
        {"id": "chuva", "batidas": [0]},
        [{"dados": {"numero": titulo, "sub": "HORA DA CHUVA · AMANHÃ",
                    "local": "PROPRIÁ", "tema": "chuva"},
          "legenda": "Chuva pela manhã."}],
    )
    card = Cartao()
    card.feed(html)
    assert card.textos["nu-dig"] + card.textos["nu-suf"] == titulo
    # A timeline atribui data-alvo ao textContent de nu-dig.
    assert card.alvo + card.textos["nu-suf"] == titulo
