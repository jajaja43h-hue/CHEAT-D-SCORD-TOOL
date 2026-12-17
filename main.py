import base64
import json
import os
import sys
import time
from typing import Any, Dict, List, Optional

import requests
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

console = Console()
API_BASE = "https://discord.com/api/v9"
TOKEN_FILE = "tokens.json"


def temizle() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def acilis() -> None:
    temizle()
    with Progress(
        SpinnerColumn(spinner_name="dots", style="bold red"),
        TextColumn("[bold white]{task.description}"),
        console=console,
        transient=True,
    ) as p:
        t = p.add_task("Cheat blox free tools...", total=None)
        time.sleep(0.5)
        p.update(t, description="Hazirlaniyor...")
        time.sleep(0.5)

    console.print(Panel.fit("[bold red]CHEAT BLOX FREE TOOLS[/bold red]", border_style="red"))
    time.sleep(0.3)


def token_oku() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2)
        return {}
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def token_yaz(d: Dict[str, Dict[str, Any]]) -> None:
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)


def basliklar(token: str) -> Dict[str, str]:
    return {
        "Authorization": token.strip(),
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Linux; Android 13; Mobile) AppleWebKit/537.36 Chrome/120.0.0.0 Mobile Safari/537.36",
    }


def hesap_bilgi(token: str) -> Optional[Dict[str, Any]]:
    try:
        r = requests.get(f"{API_BASE}/users/@me", headers=basliklar(token), timeout=10)
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def durum_ayarla(token: str, metin: str = "/cheatbloxFree") -> bool:
    try:
        r = requests.patch(
            f"{API_BASE}/users/@me/settings",
            headers=basliklar(token),
            json={"status": "online", "custom_status": {"text": metin}},
            timeout=10,
        )
        return r.status_code == 200
    except Exception:
        return False


def hesap_sec(veriler: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not veriler:
        console.print("[red]Token yok.[/red]")
        time.sleep(1)
        return None

    ids = list(veriler.keys())
    for i, uid in enumerate(ids, start=1):
        console.print(f"[{i}] {veriler[uid].get('username')} ({uid})")

    try:
        s = int(input("Secim: ").strip())
        if 1 <= s <= len(ids):
            return veriler[ids[s - 1]]
    except ValueError:
        pass

    console.print("[red]Hatali secim.[/red]")
    time.sleep(1)
    return None


def token_menusu() -> None:
    while True:
        temizle()
        veriler = token_oku()
        console.print(Panel("[bold red]TOKEN YONETIMI[/bold red]", border_style="red"))

        if veriler:
            t = Table(show_header=True, header_style="bold cyan")
            t.add_column("No", width=4)
            t.add_column("Kullanici")
            t.add_column("ID")
            for i, (uid, info) in enumerate(veriler.items(), start=1):
                t.add_row(str(i), info.get("username", "?"), uid)
            console.print(t)

        console.print("\n[1] Token Ekle\n[2] Token Kaldir\n[0] Geri")
        sec = input("\n> ").strip()

        if sec == "1":
            tok = input("Token: ").strip()
            if not tok:
                continue
            u = hesap_bilgi(tok)
            if not u:
                console.print("[red]Gecersiz token.[/red]")
                time.sleep(1)
                continue
            uid = str(u.get("id"))
            uname = f"{u.get('username')}#{u.get('discriminator', '0')}"
            veriler[uid] = {"token": tok, "username": uname}
            token_yaz(veriler)
            ok = durum_ayarla(tok, "/cheatbloxFree")
            console.print(f"[green]Eklendi: {uname}[/green]" + (" | [cyan]/cheatbloxFree[/cyan]" if ok else ""))
            time.sleep(1.2)

        elif sec == "2" and veriler:
            ids = list(veriler.keys())
            try:
                no = int(input("No: ").strip())
                if 1 <= no <= len(ids):
                    sil = veriler.pop(ids[no - 1])
                    token_yaz(veriler)
                    console.print(f"[green]Silindi: {sil.get('username')}[/green]")
            except ValueError:
                pass
            time.sleep(1)

        elif sec == "0":
            break


def sunucu_kopyala() -> None:
    temizle()
    console.print(Panel("[bold red]SELF - BOT (SUNUCU KOPYALAMA)[/bold red]", border_style="red"))

    veriler = token_oku()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    hdrs = basliklar(hesap["token"])
    s1 = input("1. Sunucu ID (Kaynak): ").strip()
    s2 = input("2. Sunucu ID (Hedef): ").strip()

    if not (s1.isdigit() and s2.isdigit()):
        console.print("[red]ID hatali.[/red]")
        time.sleep(1)
        return

    r2 = requests.get(f"{API_BASE}/guilds/{s2}", headers=hdrs, timeout=10)
    if r2.status_code != 200:
        console.print(f"[red]2. sunucu yetki/erisim hatasi ({r2.status_code}).[/red]")
        time.sleep(1.2)
        return

    r1_kan = requests.get(f"{API_BASE}/guilds/{s1}/channels", headers=hdrs, timeout=10)
    if r1_kan.status_code != 200:
        console.print(f"[red]1. sunucu kanallari alinamadi ({r1_kan.status_code}).[/red]")
        time.sleep(1.2)
        return

    # 2. sunucudaki mevcut kanalları sil
    r2_kan = requests.get(f"{API_BASE}/guilds/{s2}/channels", headers=hdrs, timeout=10)
    if r2_kan.status_code == 200:
        mevcut_kanallar: List[Dict[str, Any]] = r2_kan.json()
        console.print(f"[yellow]2. sunucudaki {len(mevcut_kanallar)} kanal siliniyor...[/yellow]")
        for mk in mevcut_kanallar:
            cid = mk.get("id")
            if cid:
                requests.delete(f"{API_BASE}/channels/{cid}", headers=hdrs, timeout=10)
                time.sleep(0.35)

    kaynak_kanallar: List[Dict[str, Any]] = r1_kan.json()
    kategoriler = sorted([c for c in kaynak_kanallar if c.get("type") == 4], key=lambda x: x.get("position", 0))
    kanallar = sorted([c for c in kaynak_kanallar if c.get("type") != 4], key=lambda x: x.get("position", 0))

    kat_map: Dict[str, str] = {}
    console.print("[cyan]Kategoriler aktariliyor...[/cyan]")
    for kat in kategoriler:
        res = requests.post(
            f"{API_BASE}/guilds/{s2}/channels",
            headers=hdrs,
            json={"name": kat.get("name"), "type": 4, "position": kat.get("position", 0)},
            timeout=10,
        )
        if res.status_code in (200, 201):
            kat_map[str(kat.get("id"))] = str(res.json().get("id"))
        time.sleep(0.4)

    console.print("[cyan]Kanallar aktariliyor...[/cyan]")
    for kan in kanallar:
        kt = kan.get("type")
        if kt not in (0, 2, 5):
            continue
        payload: Dict[str, Any] = {
            "name": kan.get("name"),
            "type": kt,
            "position": kan.get("position", 0),
        }
        if kan.get("topic"):
            payload["topic"] = kan.get("topic")
        if kt == 2:
            payload["bitrate"] = min(kan.get("bitrate", 64000), 96000)
            payload["user_limit"] = kan.get("user_limit", 0)
        pid = kan.get("parent_id")
        if pid and str(pid) in kat_map:
            payload["parent_id"] = kat_map[str(pid)]

        requests.post(f"{API_BASE}/guilds/{s2}/channels", headers=hdrs, json=payload, timeout=10)
        time.sleep(0.4)

    r1_emo = requests.get(f"{API_BASE}/guilds/{s1}/emojis", headers=hdrs, timeout=10)
    if r1_emo.status_code == 200:
        emojiler = r1_emo.json()
        console.print(f"[cyan]{len(emojiler)} emoji aktariliyor...[/cyan]")
        for em in emojiler:
            eid = em.get("id")
            ename = em.get("name")
            anim = em.get("animated", False)
            ext = "gif" if anim else "png"
            mime = "image/gif" if anim else "image/png"
            img = requests.get(f"https://cdn.discordapp.com/emojis/{eid}.{ext}", timeout=10)
            if img.status_code == 200:
                b64 = base64.b64encode(img.content).decode("utf-8")
                requests.post(
                    f"{API_BASE}/guilds/{s2}/emojis",
                    headers=hdrs,
                    json={"name": ename, "image": f"data:{mime};base64,{b64}"},
                    timeout=10,
                )
                time.sleep(0.8)

    console.print("[green]Tamamlandi.[/green]")
    input("\nEnter...")


def orbs_kas() -> None:
    temizle()
    console.print(Panel("[bold red]ORBS KASMA[/bold red]", border_style="red"))

    veriler = token_oku()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    hdrs = basliklar(hesap["token"])
    r = requests.get(f"{API_BASE}/quests/@me", headers=hdrs, timeout=10)
    if r.status_code != 200:
        console.print(f"[red]Gorevler alinamadi ({r.status_code}).[/red]")
        input("\nEnter...")
        return

    data = r.json()
    gorevler = data.get("quests", []) if isinstance(data, dict) else []
    if not gorevler:
        console.print("[yellow]Aktif gorev bulunamadi.[/yellow]")
        input("\nEnter...")
        return

    for q in gorevler:
        qid = q.get("id")
        if not qid:
            continue
        console.print(f"[cyan]Gorev isleniyor: {qid}[/cyan]")

        # Görev kabul / başlatma isteği
        r_enroll = requests.post(
            f"{API_BASE}/quests/{qid}/enroll",
            headers=hdrs,
            json={"location": 1},
            timeout=10,
        )
        console.print(f"  Enroll: {r_enroll.status_code}")

        # İlerleme / tamamlama isteği denemesi
        r_prog = requests.post(
            f"{API_BASE}/quests/{qid}/progress",
            headers=hdrs,
            json={"timestamp": time.time()},
            timeout=10,
        )
        console.print(f"  Progress: {r_prog.status_code}")

        r_claim = requests.post(
            f"{API_BASE}/quests/{qid}/claim-reward",
            headers=hdrs,
            json={},
            timeout=10,
        )
        console.print(f"  Claim: {r_claim.status_code}")
        time.sleep(0.8)

    input("\nEnter...")


def hesap_aktif() -> None:
    temizle()
    console.print(Panel("[bold red]HESAP AKTIF GOSTERME[/bold red]", border_style="red"))

    veriler = token_oku()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    tok = hesap["token"]
    ok = durum_ayarla(tok, "/cheatbloxFree")
    console.print("[green]Aktif (/cheatbloxFree)[/green]" if ok else "[red]Guncellenemedi.[/red]")

    try:
        sn = int(input("Sure (sn, 0=cik): ").strip())
    except ValueError:
        sn = 0

    if sn > 0:
        try:
            for _ in range(sn):
                hesap_bilgi(tok)
                time.sleep(1)
        except KeyboardInterrupt:
            pass

    input("\nEnter...")


def menu() -> None:
    acilis()
    while True:
        temizle()
        veriler = token_oku()
        console.print(Panel(f"[bold red]CHEAT BLOX FREE TOOLS[/bold red] | Hesap: {len(veriler)}", border_style="red"))
        console.print("[1] Self - Bot (Sunucu Kopyalama)")
        console.print("[2] Orbs Kasma")
        console.print("[3] Hesap Aktif Gosterme")
        console.print("[4] Token Yonetimi")
        console.print("[0] Cikis")

        sec = input("\n> ").strip()
        if sec == "1":
            sunucu_kopyala()
        elif sec == "2":
            orbs_kas()
        elif sec == "3":
            hesap_aktif()
        elif sec == "4":
            token_menusu()
        elif sec == "0":
            sys.exit(0)


if __name__ == "__main__":
    menu()
