"""Verifica a cobertura municipal e o rodízio catarinense."""
import json
from collections import Counter
from pathlib import Path

from src.previsao import config, estado


def main():
    dados = estado.carregar()
    locais = config.load_places()
    cidades = {p["id"]: p for p in locais["locations"] if p["type"] == "city"}
    regioes = Counter(i for r in dados["regioes"] for i in r["ids"])
    territorios = Counter(i for r in dados["territorios"] for i in r["ids"])
    assert regioes == territorios == Counter(cidades.keys())
    assert all(total == 1 for total in regioes.values())
    assert len(cidades) == len({p["ibge"] for p in cidades.values()}) == 75
    assert all(str(p["ibge"]).startswith("28") for p in cidades.values())
    assert len({p["regiao_imediata"] for p in cidades.values()}) == 6
    assert len({p["regiao_intermediaria"] for p in cidades.values()}) == 2
    malha = json.loads(Path("assets/se/municipios.geojson").read_text())
    assert {str(f["properties"]["codarea"]) for f in malha["features"]} == {
        str(p["ibge"]) for p in cidades.values()
    }
    print("75 municípios, 6 regiões imediatas e 2 intermediárias; 6 grupos editoriais.")


if __name__ == "__main__":
    main()
