import json
import os
from collections import Counter
from pathlib import Path

from supabase import Client, create_client

from utils.env import load_env


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = BASE_DIR.parent / "frontend" / "static" / "data" / "species-count.json"
PAGE_SIZE = 1000

load_env()

def generate_species_count(supabase: Client, output_path: Path = OUTPUT_PATH) -> None:
    counts: Counter[str] = Counter()
    offset = 0

    while True:
        response = (
            supabase.table("tree_coordinates")
            .select("tree_type_german")
            .range(offset, offset + PAGE_SIZE - 1)
            .execute()
        )
        rows = response.data

        for row in rows:
            species = row.get("tree_type_german")
            if isinstance(species, str) and species.strip():
                counts[species] += 1

        if len(rows) < PAGE_SIZE:
            break
        offset += PAGE_SIZE

    output_path.parent.mkdir(parents=True, exist_ok=True)
    sorted_counts = dict(sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold())))
    output_path.write_text(json.dumps(sorted_counts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    load_env()

    url = os.environ.get("VITE_SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        raise ValueError("VITE_SUPABASE_URL und SUPABASE_SERVICE_ROLE_KEY müssen in .env/.env.local gesetzt sein")

    generate_species_count(create_client(url, key))


if __name__ == "__main__":
    main()
