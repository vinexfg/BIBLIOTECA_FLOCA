import csv
import os
import shutil
import tempfile

from config import DATA_FILE


def _rotacionar_backup(data_file):
    """Mantém até 5 cópias: .bak (mais recente) ... .bak.4 (mais antiga)."""
    base = data_file + ".bak"
    # remove a cópia mais antiga
    mais_antigo = base + ".4"
    if os.path.exists(mais_antigo):
        os.remove(mais_antigo)
    # desloca .3 -> .4, .2 -> .3, .1 -> .2
    for i in (3, 2, 1):
        origem = base + f".{i}"
        if os.path.exists(origem):
            os.replace(origem, base + f".{i + 1}")
    # .bak atual vira .bak.1
    if os.path.exists(base):
        os.replace(base, base + ".1")
    # nova cópia do arquivo atual
    if os.path.exists(data_file):
        shutil.copy2(data_file, base)


def read_records():
    if not os.path.exists(DATA_FILE):
        return []
    records = []
    with open(DATA_FILE, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row:
                continue
            devolvido_raw = (row.get("devolvido") or "").strip().lower()
            devolvido = devolvido_raw in {"1", "true", "sim", "yes"}
            records.append(
                {
                    "nome": (row.get("nome") or "").strip(),
                    "cpf": (row.get("cpf") or "").strip(),
                    "telefone": (row.get("telefone") or "").strip(),
                    "livro": (row.get("livro") or "").strip(),
                    "data_emprestimo": (row.get("data_emprestimo") or "").strip(),
                    "devolvido": devolvido,
                    "data_devolucao": (row.get("data_devolucao") or "").strip(),
                }
            )
    return records


def write_records(records):
    data_dir = os.path.dirname(DATA_FILE)
    if os.path.exists(DATA_FILE):
        _rotacionar_backup(DATA_FILE)
    fd, tmp_path = tempfile.mkstemp(dir=data_dir, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "nome",
                    "cpf",
                    "telefone",
                    "livro",
                    "data_emprestimo",
                    "devolvido",
                    "data_devolucao",
                ],
            )
            writer.writeheader()
            for rec in records:
                writer.writerow(
                    {
                        "nome": rec.get("nome", ""),
                        "cpf": rec.get("cpf", ""),
                        "telefone": rec.get("telefone", ""),
                        "livro": rec.get("livro", ""),
                        "data_emprestimo": rec.get("data_emprestimo", ""),
                        "devolvido": "1" if rec.get("devolvido") else "0",
                        "data_devolucao": rec.get("data_devolucao", ""),
                    }
                )
        shutil.move(tmp_path, DATA_FILE)
    except Exception:
        os.unlink(tmp_path)
        raise
