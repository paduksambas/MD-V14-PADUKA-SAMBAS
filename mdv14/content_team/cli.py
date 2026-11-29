"""CLI interface for the Paduka Sambas 8-Agent Content Team."""
from __future__ import annotations

import argparse
import json
import os
import sys

from .orchestrator import ContentTeamOrchestrator


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m mdv14.content_team.cli",
        description="Paduka Sambas 8-Agent Editorial Content Production Engine"
    )
    parser.add_argument("--channel", type=str, default="facebook", choices=["facebook", "blogger"], help="Kanal target editorial: 'facebook' (Social Copy) atau 'blogger' (Artikel Panjang Jurnalistik)")
    parser.add_argument("--topic", type=str, default=None, help="Topik berita atau isu kebijakan untuk diproses")
    parser.add_argument("--category", type=str, default="Nasional & Kebijakan", help="Kategori berita")
    parser.add_argument("--format", type=str, default=None, choices=["feed_card_4_5", "story_9_16", "discussion_text", "reels_script", "blogger_article"], help="Format target postingan")
    parser.add_argument("--output-json", type=str, default=None, help="Jalur simpan hasil produksi dalam JSON")
    parser.add_argument("--output-md", type=str, default=None, help="Jalur simpan dokumen editorial dossier dalam Markdown")
    parser.add_argument("--output-article-md", type=str, default=None, help="Jalur simpan berkas artikel Blogger utuh (.md) dengan YAML frontmatter")
    parser.add_argument("--list-agents", action="store_true", help="Tampilkan daftar lengkap 8 agen, jabatan, dan pola berpikirnya")
    parser.add_argument("--min-score", type=float, default=80.0, help="Nilai ambang batas kelulusan standar konten 100%%")

    args = parser.parse_args(argv)
    orchestrator = ContentTeamOrchestrator(minimum_quality_score=args.min_score)

    if args.list_agents:
        personas = orchestrator.get_all_agent_personas()
        print("\n" + "=" * 80)
        print("🏛️ DAFTAR SPESIALIS TIM KONTEN REDAKSI PADUKA SAMBAS (MD-V14)")
        print("=" * 80)
        for i, p in enumerate(personas, 1):
            print(f"\n[{i:02d}] {p.name} — {p.job_title}")
            print(f"     ID Agen    : {p.agent_id}")
            print(f"     Peran Utama: {p.role_description}")
            print(f"     Mindset    : {', '.join(p.thinking_patterns)}")
        print("\n" + "=" * 80)
        return 0

    channel = args.channel.lower()
    target_format = args.format or ("blogger_article" if channel == "blogger" else "feed_card_4_5")
    topic = args.topic or ("Optimalisasi Ketahanan Pangan dan Hilirisasi Pertanian Daerah Sambas" if channel == "blogger" else "Lonjakan Minat Publik pada Transparansi Kebijakan dan Stabilitas Ekonomi Riil")

    print(f"\n[*] Menjalankan Content Production Pipeline Paduka Sambas...")
    print(f"[*] Kanal Target : {'📝 Paduka Sambas Blogspot (Artikel Panjang)' if channel == 'blogger' else '📱 Facebook Paduka Sambas (Social Copy)'}")
    print(f"[*] Topik Target : {topic}")
    print(f"[*] Format Target: {target_format}")

    package = orchestrator.run_on_topic(topic=topic, category=args.category, format_type=target_format, channel=channel)
    score = package.quality_scorecard

    print(f"[+] Produksi Selesai! ID: {package.production_id}")
    print(f"[+] Total Skor Kualitas : {score.total_score:.2f} / 100%")
    print(f"[+] Verdik Kelayakan    : {score.verdict}")
    print(f"[+] Target Slot Tayang  : {package.editorial_schedule.scheduled_slot_wib}")

    if args.output_json:
        os.makedirs(os.path.dirname(os.path.abspath(args.output_json)), exist_ok=True)
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(package.to_dict(), f, indent=2, ensure_ascii=False)
        print(f"[+] Berkas JSON disimpan di: {args.output_json}")

    if args.output_md:
        os.makedirs(os.path.dirname(os.path.abspath(args.output_md)), exist_ok=True)
        md_text = orchestrator.render_markdown_package(package)
        with open(args.output_md, "w", encoding="utf-8") as f:
            f.write(md_text)
        print(f"[+] Dossier Editorial Markdown disimpan di: {args.output_md}")

    if args.output_article_md and channel == "blogger":
        os.makedirs(os.path.dirname(os.path.abspath(args.output_article_md)), exist_ok=True)
        raw_article = orchestrator.render_blogger_post_markdown(package)
        with open(args.output_article_md, "w", encoding="utf-8") as f:
            f.write(raw_article)
        print(f"[+] Berkas Artikel Blogger (.md) disimpan di: {args.output_article_md}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
