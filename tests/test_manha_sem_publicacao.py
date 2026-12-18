"""Regressões: cron atrasado e execução verde sem publicação confirmada."""
import datetime as dt
import json
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def executar_trava(tmp_path, monkeypatch, hora, itens=(), evento='schedule'):
    wf = yaml.safe_load((ROOT / '.github/workflows/reel_manha.yml').read_text())
    script = wf['jobs']['trava']['steps'][1]['run'].split("<<'PY'\n", 1)[1].rsplit('\nPY', 1)[0]
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'data').mkdir()
    (tmp_path / 'data/editorial_queue.json').write_text(json.dumps(itens))
    for k, v in {**wf['env'], 'EVENTO': evento, 'GITHUB_OUTPUT': str(tmp_path / 'output'),
                 'GITHUB_STEP_SUMMARY': str(tmp_path / 'summary')}.items():
        monkeypatch.setenv(k, str(v))
    class Relogio(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 18, hora, 44, tzinfo=tz)
    with patch('datetime.datetime', Relogio):
        exec(compile(script, 'trava', 'exec'), {})
    return (tmp_path / 'output').read_text()


def test_atraso_sem_video_nao_pode_terminar_verde(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match='sem media_id confirmado'):
        executar_trava(tmp_path, monkeypatch, 13)


def test_atraso_com_video_confirmado_nao_duplica(tmp_path, monkeypatch):
    item = {'status': 'published', 'media_id': '123', 'published_at': '2026-12-18T06:00:00-03:00',
            'format': 'chove_onde'}
    assert 'pular=sim' in executar_trava(tmp_path, monkeypatch, 13, [item])


def test_status_sem_media_id_nao_bloqueia_recuperacao(tmp_path, monkeypatch):
    item = {'status': 'published', 'published_at': '2026-12-18T06:00:00-03:00', 'format': 'chove_onde'}
    assert 'pular=nao' in executar_trava(tmp_path, monkeypatch, 8, [item])


def test_manual_pode_recuperar_apos_prazo(tmp_path, monkeypatch):
    assert 'pular=nao' in executar_trava(tmp_path, monkeypatch, 13, evento='workflow_dispatch')


def test_monitor_detecta_turno_ausente_mesmo_sem_runs_com_erro(tmp_path, monkeypatch):
    wf = yaml.safe_load((ROOT / '.github/workflows/monitor_falhas.yml').read_text())
    script = wf['jobs']['conferir']['steps'][1]['run'].split("<<'PY' > relatorio.md\n", 1)[1].split('\nPY', 1)[0]
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv('GITHUB_ENV', str(tmp_path / 'env'))
    class Relogio(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 18, 9, 0, tzinfo=tz)
    with patch('datetime.datetime', Relogio), patch('subprocess.check_output', return_value=b'[]'):
        exec(compile(script, 'monitor', 'exec'), {})
    assert 'GRAVE=1' in (tmp_path / 'env').read_text()
