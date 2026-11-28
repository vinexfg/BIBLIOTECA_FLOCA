import csv
import os
import shutil
import tempfile

from config import DATA_FILE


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
        shutil.copy2(DATA_FILE, DATA_FILE + ".bak")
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
