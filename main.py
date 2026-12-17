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


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def acilis_animasyonu() -> None:
    clear_screen()
    with Progress(
        SpinnerColumn(spinner_name="dots", style="bold red"),
        TextColumn("[bold white]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task1 = progress.add_task("Cheat blox free tools baslatiliyor...", total=None)
        time.sleep(0.7)
        progress.update(task1, description="Moduller kontrol ediliyor...")
        time.sleep(0.7)
        progress.update(task1, description="Arayuz hazirlaniyor...")
        time.sleep(0.6)

    console.print(
        Panel.fit(
            "[bold red]CHEAT BLOX FREE TOOLS[/bold red]\n[dim white]Termux CLI Yonetim Paneli[/dim white]",
            border_style="red",
        )
    )
    time.sleep(0.5)


def tokenleri_yukle() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2)
        return {}
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def tokenleri_kaydet(data: Dict[str, Dict[str, Any]]) -> None:
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def headers_olustur(token: str) -> Dict[str, str]:
    return {
        "Authorization": token.strip(),
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Linux; Android 13; Mobile) AppleWebKit/537.36 Chrome/120.0.0.0 Mobile Safari/537.36",
    }


def hesap_bilgisi_al(token: str) -> Optional[Dict[str, Any]]:
    try:
        resp = requests.get(f"{API_BASE}/users/@me", headers=headers_olustur(token), timeout=10)
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception:
        return None


def durum_guncelle(token: str, durum_metni: str = "/cheatbloxFree", status: str = "online") -> bool:
    payload = {
        "status": status,
        "custom_status": {
            "text": durum_metni,
        },
    }
    try:
        resp = requests.patch(
            f"{API_BASE}/users/@me/settings",
            headers=headers_olustur(token),
            json=payload,
            timeout=10,
        )
        return resp.status_code == 200
    except Exception:
        return False


def token_yonetimi_menusu() -> None:
    while True:
        clear_screen()
        veriler = tokenleri_yukle()
        console.print(Panel("[bold red]TOKEN YONETIMI[/bold red]", border_style="red"))

        if veriler:
            tablo = Table(show_header=True, header_style="bold cyan")
            tablo.add_column("No", width=5)
            tablo.add_column("Kullanici")
            tablo.add_column("ID")
            for idx, (uid, info) in enumerate(veriler.items(), start=1):
                tablo.add_row(str(idx), info.get("username", "Bilinmiyor"), uid)
            console.print(tablo)
        else:
            console.print("[yellow]Kayitli token bulunmuyor.[/yellow]")

        console.print("\n[1] Yeni Token Ekle (ve /cheatbloxFree durumunu ayarla)")
        console.print("[2] Kayitli Token Kaldir")
        console.print("[0] Ana Menuye Don")

        secim = input("\nSeciminiz: ").strip()
        if secim == "1":
            yeni_token = input("Hesap Tokenini Girin: ").strip()
            if not yeni_token:
                console.print("[red]Token bos olamaz![/red]")
                time.sleep(1)
                continue

            kullanici = hesap_bilgisi_al(yeni_token)
            if not kullanici:
                console.print("[red]Token gecersiz veya baglanti basarisiz![/red]")
                time.sleep(1.5)
                continue

            uid = str(kullanici.get("id"))
            username = f"{kullanici.get('username')}#{kullanici.get('discriminator', '0')}"
            veriler[uid] = {
                "token": yeni_token,
                "username": username,
                "added_at": int(time.time()),
            }
            tokenleri_kaydet(veriler)

            durum_ok = durum_guncelle(yeni_token, "/cheatbloxFree", "online")
            console.print(f"[green]Token kaydedildi: {username}[/green]")
            if durum_ok:
                console.print("[green]Hesap durumu '/cheatbloxFree' olarak ayarlandi.[/green]")
            else:
                console.print("[yellow]Token kaydedildi ancak durum guncellenemedi.[/yellow]")
            time.sleep(1.5)

        elif secim == "2":
            if not veriler:
                continue
            uid_liste = list(veriler.keys())
            try:
                no = int(input("Kaldirilacak Token No: ").strip())
                if 1 <= no <= len(uid_liste):
                    hedef_uid = uid_liste[no - 1]
                    silinen = veriler.pop(hedef_uid)
                    tokenleri_kaydet(veriler)
                    console.print(f"[green]Kaldirildi: {silinen.get('username')}[/green]")
                else:
                    console.print("[red]Gecersiz numara![/red]")
            except ValueError:
                console.print("[red]Sayi girin![/red]")
            time.sleep(1.2)

        elif secim == "0":
            break


def hesap_sec(veriler: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not veriler:
        console.print("[red]Once Token Yonetimi'nden bir hesap tokeni ekleyin![/red]")
        time.sleep(1.5)
        return None

    uid_liste = list(veriler.keys())
    console.print("\n[bold cyan]Kayitli Hesaplar:[/bold cyan]")
    for idx, uid in enumerate(uid_liste, start=1):
        console.print(f"[{idx}] {veriler[uid].get('username')} ({uid})")

    try:
        secim = int(input("Hesap No secin: ").strip())
        if 1 <= secim <= len(uid_liste):
            return veriler[uid_liste[secim - 1]]
    except ValueError:
        pass

    console.print("[red]Gecersiz secim![/red]")
    time.sleep(1.2)
    return None


def self_bot_sunucu_kopyalama() -> None:
    clear_screen()
    console.print(Panel("[bold red]SELF - BOT (SUNUCU KOPYALAMA)[/bold red]", border_style="red"))

    veriler = tokenleri_yukle()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    token = hesap["token"]
    hdrs = headers_olustur(token)

    kaynak_sunucu_id = input("1. Sunucu ID (Kopyalanacak Sunucu): ").strip()
    hedef_sunucu_id = input("2. Sunucu ID (Yetkili Oldugunuz Hedef Sunucu): ").strip()

    if not kaynak_sunucu_id.isdigit() or not hedef_sunucu_id.isdigit():
        console.print("[red]Sunucu ID'leri yalnizca rakamlardan olusmalidir![/red]")
        time.sleep(1.5)
        return

    # 2. sunucuda yetki/erişim kontrolü
    hedef_resp = requests.get(f"{API_BASE}/guilds/{hedef_sunucu_id}", headers=hdrs, timeout=10)
    if hedef_resp.status_code != 200:
        console.print(f"[red]2. sunucuya erisilemedi veya yetki yok (Kod: {hedef_resp.status_code})[/red]")
        time.sleep(1.5)
        return

    kanallar_resp = requests.get(f"{API_BASE}/guilds/{kaynak_sunucu_id}/channels", headers=hdrs, timeout=10)
    if kanallar_resp.status_code != 200:
        console.print(f"[red]1. sunucu kanallari alinamadi (Kod: {kanallar_resp.status_code})[/red]")
        time.sleep(1.5)
        return

    kanallar: List[Dict[str, Any]] = kanallar_resp.json()
    kategoriler = sorted([c for c in kanallar if c.get("type") == 4], key=lambda x: x.get("position", 0))
    diger_kanallar = sorted([c for c in kanallar if c.get("type") != 4], key=lambda x: x.get("position", 0))

    kategori_eslesme: Dict[str, str] = {}

    console.print("[cyan]Kategoriler kopyalaniyor...[/cyan]")
    for kat in kategoriler:
        payload = {
            "name": kat.get("name"),
            "type": 4,
            "position": kat.get("position", 0),
        }
        r = requests.post(f"{API_BASE}/guilds/{hedef_sunucu_id}/channels", headers=hdrs, json=payload, timeout=10)
        if r.status_code in (200, 201):
            yeni_kat = r.json()
            kategori_eslesme[str(kat.get("id"))] = str(yeni_kat.get("id"))
        time.sleep(0.4)

    console.print("[cyan]Kanallar kopyalaniyor...[/cyan]")
    for kan in diger_kanallar:
        kan_tip = kan.get("type")
        if kan_tip not in (0, 2, 5):  # Metin, Ses, Duyuru
            continue
        payload: Dict[str, Any] = {
            "name": kan.get("name"),
            "type": kan_tip,
            "position": kan.get("position", 0),
        }
        if kan.get("topic"):
            payload["topic"] = kan.get("topic")
        if kan_tip == 2:
            payload["bitrate"] = min(kan.get("bitrate", 64000), 96000)
            payload["user_limit"] = kan.get("user_limit", 0)
        parent_id = kan.get("parent_id")
        if parent_id and str(parent_id) in kategori_eslesme:
            payload["parent_id"] = kategori_eslesme[str(parent_id)]

        requests.post(f"{API_BASE}/guilds/{hedef_sunucu_id}/channels", headers=hdrs, json=payload, timeout=10)
        time.sleep(0.4)

    # Emojileri kopyalama (standart URL üzerinden indirip base64 ile yükleme)
    emojiler_resp = requests.get(f"{API_BASE}/guilds/{kaynak_sunucu_id}/emojis", headers=hdrs, timeout=10)
    if emojiler_resp.status_code == 200:
        emojiler = emojiler_resp.json()
        console.print(f"[cyan]{len(emojiler)} emoji kontrol ediliyor...[/cyan]")
        import base64

        for em in emojiler:
            em_id = em.get("id")
            em_name = em.get("name")
            animated = em.get("animated", False)
            ext = "gif" if animated else "png"
            mime = "image/gif" if animated else "image/png"
            img_url = f"https://cdn.discordapp.com/emojis/{em_id}.{ext}"

            img_r = requests.get(img_url, timeout=10)
            if img_r.status_code == 200:
                b64 = base64.b64encode(img_r.content).decode("utf-8")
                em_payload = {
                    "name": em_name,
                    "image": f"data:{mime};base64,{b64}",
                }
                requests.post(f"{API_BASE}/guilds/{hedef_sunucu_id}/emojis", headers=hdrs, json=em_payload, timeout=10)
                time.sleep(0.8)

    console.print("[green]Sunucu kopyalama islemi tamamlandi![/green]")
    input("\nDevam etmek icin Enter'a basin...")


def orbs_kasma_modulu() -> None:
    clear_screen()
    console.print(Panel("[bold red]ORBS KASMA[/bold red]", border_style="red"))

    veriler = tokenleri_yukle()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    token = hesap["token"]
    hdrs = headers_olustur(token)

    console.print("[cyan]Aktif gorevler sorgulaniyor...[/cyan]")
    # Discord'un gorev (quests) uc noktalari istemci surumune gore degisebilir
    resp = requests.get(f"{API_BASE}/quests/@me", headers=hdrs, timeout=10)
    if resp.status_code != 200:
        console.print(
            f"[yellow]Gorev listesi alinamadi (Durum Kodu: {resp.status_code}). "
            "Discord gorev/odul akislari istemci dogrulamasi ve guncel endpoint gerektirebilir.[/yellow]"
        )
        input("\nDevam etmek icin Enter'a basin...")
        return

    data = resp.json()
    quests = data.get("quests", []) if isinstance(data, dict) else []
    console.print(f"[green]Bulunan gorev kaydi sayisi: {len(quests)}[/green]")
    for q in quests[:5]:
        q_id = q.get("id")
        cfg = q.get("config", {})
        messages = cfg.get("messages", {})
        console.print(f"- Gorev ID: {q_id} | Baslik: {messages.get('quest_name', 'Bilinmiyor')}")

    console.print(
        "\n[dim]Not: Video izleme veya oyun oynama gorevlerinin sunucu tarafli dogrulamasi "
        "icin gorev tipine ozel ilerleme/odul isteklerinin guncel istemci verileriyle eslesmesi gerekir.[/dim]"
    )
    input("\nDevam etmek icin Enter'a basin...")


def hesap_aktif_gosterme() -> None:
    clear_screen()
    console.print(Panel("[bold red]HESAP AKTIF GOSTERME[/bold red]", border_style="red"))

    veriler = tokenleri_yukle()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    token = hesap["token"]
    durum_ok = durum_guncelle(token, "/cheatbloxFree", "online")
    if durum_ok:
        console.print("[green]Hesap aktif ('online') yapildi ve durum '/cheatbloxFree' olarak guncellendi![/green]")
    else:
        console.print("[red]Durum guncellenemedi. Token veya API kisitlamalarini kontrol edin.[/red]")

    süre = input("Aktif tutma suresi (saniye, cikmak icin 0): ").strip()
    try:
        bekle = int(süre)
    except ValueError:
        bekle = 0

    if bekle > 0:
        console.print(f"[cyan]{bekle} saniye boyunca baglanti canli tutuluyor... (Durdurmak icin Ctrl+C)[/cyan]")
        try:
            for _ in range(bekle):
                hesap_bilgisi_al(token)
                time.sleep(1)
        except KeyboardInterrupt:
            console.print("\n[yellow]Islem kullanici tarafindan durduruldu.[/yellow]")

    input("\nDevam etmek icin Enter'a basin...")


def ana_menu() -> None:
    acilis_animasyonu()
    while True:
        clear_screen()
        veriler = tokenleri_yukle()
        console.print(
            Panel(
                f"[bold red]CHEAT BLOX FREE TOOLS[/bold red]\n"
                f"[dim]Kayitli Hesap Sayisi: {len(veriler)} | Durum Metni: /cheatbloxFree[/dim]",
                border_style="red",
            )
        )
        console.print("[1] Self - Bot (Sunucu Kopyalama)")
        console.print("[2] Orbs Kasma")
        console.print("[3] Hesap Aktif Gosterme")
        console.print("[4] Token Yonetimi (Ekle / Kaldir)")
        console.print("[0] Cikis")

        secim = input("\nSeciminiz: ").strip()
        if secim == "1":
            self_bot_sunucu_kopyalama()
        elif secim == "2":
            orbs_kasma_modulu()
        elif secim == "3":
            hesap_aktif_gosterme()
        elif secim == "4":
            token_yonetimi_menusu()
        elif secim == "0":
            console.print("[bold red]Cikis yapiliyor...[/bold red]")
            sys.exit(0)
        else:
            console.print("[red]Gecersiz secim![/red]")
            time.sleep(1)


if __name__ == "__main__":
    ana_menu()
  
