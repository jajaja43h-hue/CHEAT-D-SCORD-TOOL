import base64
import json
import os
import random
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


def acilis_animasyonu() -> None:
    temizle()
    with Progress(
        SpinnerColumn(spinner_name="dots", style="bold red"),
        TextColumn("[bold white]{task.description}"),
        console=console,
        transient=True,
    ) as ilerleme:
        gorev = ilerleme.add_task("Cheat blox free tools baslatiliyor...", total=None)
        time.sleep(0.5)
        ilerleme.update(gorev, description="Hesap ve modul altyapisi yukleniyor...")
        time.sleep(0.5)

    console.print(
        Panel.fit(
            "[bold red]CHEAT BLOX FREE TOOLS[/bold red]\n"
            "[white]Termux Hesap, Sunucu ve Otomasyon Paneli[/white]",
            border_style="red",
        )
    )
    time.sleep(0.35)


def token_oku() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2)
        return {}
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            veri = json.load(f)
            return veri if isinstance(veri, dict) else {}
    except Exception:
        return {}


def token_yaz(veri: Dict[str, Dict[str, Any]]) -> None:
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        json.dump(veri, f, indent=2, ensure_ascii=False)


def basliklar(token: str) -> Dict[str, str]:
    return {
        "Authorization": token.strip(),
        "Content-Type": "application/json",
        "User-Agent": (
            "Mozilla/5.0 (Linux; Android 13; Mobile) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Mobile Safari/537.36"
        ),
    }


def hesap_bilgi(token: str) -> Optional[Dict[str, Any]]:
    try:
        r = requests.get(f"{API_BASE}/users/@me", headers=basliklar(token), timeout=10)
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def durum_ayarla(token: str, durum_metni: str = "/cheatbloxFree") -> bool:
    try:
        r = requests.patch(
            f"{API_BASE}/users/@me/settings",
            headers=basliklar(token),
            json={"status": "online", "custom_status": {"text": durum_metni}},
            timeout=10,
        )
        return r.status_code == 200
    except Exception:
        return False


def hesap_sec(veriler: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not veriler:
        console.print("[red]Kayitli hesap bulunamadi. Once Token Yonetimi'nden token ekleyin.[/red]")
        time.sleep(1.3)
        return None

    idler = list(veriler.keys())
    console.print("\n[bold cyan]Islem yapilacak hesabi secin:[/bold cyan]")
    for sira, uid in enumerate(idler, start=1):
        console.print(f"[{sira}] {veriler[uid].get('username', 'Bilinmiyor')} (ID: {uid})")

    try:
        secim = int(input("Hesap numarasi: ").strip())
        if 1 <= secim <= len(idler):
            return veriler[idler[secim - 1]]
    except ValueError:
        pass

    console.print("[red]Gecersiz hesap numarasi girdiniz.[/red]")
    time.sleep(1)
    return None


def token_menusu() -> None:
    while True:
        temizle()
        veriler = token_oku()
        console.print(
            Panel(
                "[bold red]TOKEN YONETIMI[/bold red]\n"
                "[white]Token eklendiginde hesap durumu otomatik '/cheatbloxFree' yapilir.[/white]",
                border_style="red",
            )
        )

        if veriler:
            tablo = Table(show_header=True, header_style="bold cyan")
            tablo.add_column("No", width=4)
            tablo.add_column("Kullanici Adi")
            tablo.add_column("Kullanici ID")
            for sira, (uid, bilgi) in enumerate(veriler.items(), start=1):
                tablo.add_row(str(sira), bilgi.get("username", "Bilinmiyor"), uid)
            console.print(tablo)
        else:
            console.print("[yellow]Henuz kayitli token yok.[/yellow]")

        console.print("\n[1] Yeni Token Ekle ve '/cheatbloxFree' Durumu Ayarla")
        console.print("[2] Kayitli Tokeni Kaldir")
        console.print("[0] Ana Menuye Don")

        secim = input("\nSeciminiz: ").strip()
        if secim == "1":
            tok = input("Discord hesap tokenini girin: ").strip()
            if not tok:
                console.print("[red]Token bos birakilamaz.[/red]")
                time.sleep(1)
                continue

            kullanici = hesap_bilgi(tok)
            if not kullanici:
                console.print("[red]Token gecersiz veya API yanit vermedi.[/red]")
                time.sleep(1.2)
                continue

            uid = str(kullanici.get("id"))
            kullanici_adi = f"{kullanici.get('username')}#{kullanici.get('discriminator', '0')}"
            veriler[uid] = {"token": tok, "username": kullanici_adi}
            token_yaz(veriler)

            durum_ok = durum_ayarla(tok, "/cheatbloxFree")
            console.print(f"[green]Hesap kaydedildi: {kullanici_adi}[/green]")
            if durum_ok:
                console.print("[cyan]Hesap durum metni '/cheatbloxFree' olarak guncellendi.[/cyan]")
            else:
                console.print("[yellow]Hesap kaydedildi fakat durum metni guncellenemedi.[/yellow]")
            time.sleep(1.3)

        elif secim == "2" and veriler:
            idler = list(veriler.keys())
            try:
                no = int(input("Kaldirilacak hesap numarasini girin: ").strip())
                if 1 <= no <= len(idler):
                    silinen = veriler.pop(idler[no - 1])
                    token_yaz(veriler)
                    console.print(f"[green]Kaldirildi: {silinen.get('username', 'Hesap')}[/green]")
                else:
                    console.print("[red]Numara listede yok.[/red]")
            except ValueError:
                console.print("[red]Lutfen gecerli bir sayi girin.[/red]")
            time.sleep(1)

        elif secim == "0":
            break


def sunucu_kopyala() -> None:
    temizle()
    console.print(
        Panel(
            "[bold red]SELF - BOT: SUNUCU KOPYALAMA[/bold red]\n"
            "[white]1. sunucudaki kategori, kanal ve emojileri 2. sunucuya aktarir.\n"
            "Once 2. sunucudaki mevcut kanallar silinir, sonra kopyalama baslar.[/white]",
            border_style="red",
        )
    )

    veriler = token_oku()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    hdrs = basliklar(hesap["token"])
    kaynak_id = input("1. Sunucu ID (Kopyalanacak kaynak sunucu): ").strip()
    hedef_id = input("2. Sunucu ID (Yetkili oldugunuz hedef sunucu): ").strip()

    if not (kaynak_id.isdigit() and hedef_id.isdigit()):
        console.print("[red]Sunucu ID'leri sadece rakamlardan olusmalidir.[/red]")
        time.sleep(1.1)
        return

    hedef_kontrol = requests.get(f"{API_BASE}/guilds/{hedef_id}", headers=hdrs, timeout=10)
    if hedef_kontrol.status_code != 200:
        console.print(f"[red]2. sunucuya erisilemedi veya yetkiniz yok (Kod: {hedef_kontrol.status_code}).[/red]")
        time.sleep(1.3)
        return

    kaynak_kanallar_resp = requests.get(f"{API_BASE}/guilds/{kaynak_id}/channels", headers=hdrs, timeout=10)
    if kaynak_kanallar_resp.status_code != 200:
        console.print(f"[red]1. sunucu kanallari okunamadi (Kod: {kaynak_kanallar_resp.status_code}).[/red]")
        time.sleep(1.3)
        return

    hedef_kanallar_resp = requests.get(f"{API_BASE}/guilds/{hedef_id}/channels", headers=hdrs, timeout=10)
    if hedef_kanallar_resp.status_code == 200:
        mevcut_kanallar: List[Dict[str, Any]] = hedef_kanallar_resp.json()
        console.print(f"[yellow]2. sunucudaki {len(mevcut_kanallar)} mevcut kanal siliniyor...[/yellow]")
        for kanal in mevcut_kanallar:
            cid = kanal.get("id")
            if cid:
                requests.delete(f"{API_BASE}/channels/{cid}", headers=hdrs, timeout=10)
                time.sleep(0.35)

    kaynak_kanallar: List[Dict[str, Any]] = kaynak_kanallar_resp.json()
    kategoriler = sorted([c for c in kaynak_kanallar if c.get("type") == 4], key=lambda x: x.get("position", 0))
    kanallar = sorted([c for c in kaynak_kanallar if c.get("type") != 4], key=lambda x: x.get("position", 0))

    kategori_haritasi: Dict[str, str] = {}
    console.print("[cyan]Kategoriler siralama korunarak olusturuluyor...[/cyan]")
    for kat in kategoriler:
        olustur_resp = requests.post(
            f"{API_BASE}/guilds/{hedef_id}/channels",
            headers=hdrs,
            json={"name": kat.get("name"), "type": 4, "position": kat.get("position", 0)},
            timeout=10,
        )
        if olustur_resp.status_code in (200, 201):
            kategori_haritasi[str(kat.get("id"))] = str(olustur_resp.json().get("id"))
        time.sleep(0.4)

    console.print("[cyan]Metin, ses ve duyuru kanallari olusturuluyor...[/cyan]")
    for kan in kanallar:
        ktip = kan.get("type")
        if ktip not in (0, 2, 5):
            continue
        govde: Dict[str, Any] = {
            "name": kan.get("name"),
            "type": ktip,
            "position": kan.get("position", 0),
        }
        if kan.get("topic"):
            govde["topic"] = kan.get("topic")
        if ktip == 2:
            govde["bitrate"] = min(kan.get("bitrate", 64000), 96000)
            govde["user_limit"] = kan.get("user_limit", 0)
        parent_id = kan.get("parent_id")
        if parent_id and str(parent_id) in kategori_haritasi:
            govde["parent_id"] = kategori_haritasi[str(parent_id)]

        requests.post(f"{API_BASE}/guilds/{hedef_id}/channels", headers=hdrs, json=govde, timeout=10)
        time.sleep(0.4)

    emojiler_resp = requests.get(f"{API_BASE}/guilds/{kaynak_id}/emojis", headers=hdrs, timeout=10)
    if emojiler_resp.status_code == 200:
        emojiler: List[Dict[str, Any]] = emojiler_resp.json()
        console.print(f"[cyan]{len(emojiler)} emoji kopyalaniyor...[/cyan]")
        for em in emojiler:
            eid = em.get("id")
            ename = em.get("name")
            anim = em.get("animated", False)
            uzanti = "gif" if anim else "png"
            mime = "image/gif" if anim else "image/png"
            resim = requests.get(f"https://cdn.discordapp.com/emojis/{eid}.{uzanti}", timeout=10)
            if resim.status_code == 200:
                b64 = base64.b64encode(resim.content).decode("utf-8")
                requests.post(
                    f"{API_BASE}/guilds/{hedef_id}/emojis",
                    headers=hdrs,
                    json={"name": ename, "image": f"data:{mime};base64,{b64}"},
                    timeout=10,
                )
                time.sleep(0.8)

    console.print("[green]Eski kanallar silindi ve yeni sunucu yapisi aktarildi.[/green]")
    input("\nAna menuye donmek icin Enter'a basin...")


def orbs_kas() -> None:
    temizle()
    console.print(
        Panel(
            "[bold red]ORBS KASMA (COKLU YONTEM DENEMESI)[/bold red]\n"
            "[white]Hesaptaki aktif gorevleri ceker; kabul, ilerleme ve odul alma isteklerini\n"
            "farkli payload/endpoint taktikleriyle sirayla dener.[/white]",
            border_style="red",
        )
    )

    veriler = token_oku()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    hdrs = basliklar(hesap["token"])
    r = requests.get(f"{API_BASE}/quests/@me", headers=hdrs, timeout=10)
    if r.status_code != 200:
        console.print(
            f"[red]Gorev listesi alinamadi (Durum Kodu: {r.status_code}).[/red]\n"
            "[yellow]Discord quest servisi istemci dogrulamasi veya yeni endpoint isteyebilir.[/yellow]"
        )
        input("\nDevam etmek icin Enter'a basin...")
        return

    veri = r.json()
    gorevler = veri.get("quests", []) if isinstance(veri, dict) else []
    if not gorevler:
        console.print("[yellow]Bu hesapta su an islenebilir aktif gorev bulunamadi.[/yellow]")
        input("\nDevam etmek icin Enter'a basin...")
        return

    for q in gorevler:
        qid = q.get("id")
        if not qid:
            continue
        baslik = (
            q.get("config", {})
            .get("messages", {})
            .get("quest_name", "Isimsiz Gorev")
        )
        console.print(f"\n[bold cyan]Gorev:[/bold cyan] {baslik} ({qid})")

        # Taktik 1: Goreve kaydolma
        for konum in (1, 2, 3):
            r_enroll = requests.post(
                f"{API_BASE}/quests/{qid}/enroll",
                headers=hdrs,
                json={"location": konum},
                timeout=10,
            )
            console.print(f"  [Enroll loc={konum}] -> {r_enroll.status_code}")
            if r_enroll.status_code in (200, 204):
                break

        # Taktik 2: Ilerleme bildirme (video/oyun/genel denemeleri)
        ilerleme_denemeleri = [
            ("video-progress", {"timestamp": time.time(), "completed": True}),
            ("heartbeat", {"stream_key": "quest", "terminal": True}),
            ("progress", {"progress": 100, "completed": True}),
        ]
        for yol, payload in ilerleme_denemeleri:
            r_prog = requests.post(
                f"{API_BASE}/quests/{qid}/{yol}",
                headers=hdrs,
                json=payload,
                timeout=10,
            )
            console.print(f"  [{yol}] -> {r_prog.status_code}")

        # Taktik 3: Odul talep etme
        for odul_yol in ("claim-reward", "claim"):
            r_claim = requests.post(
                f"{API_BASE}/quests/{qid}/{odul_yol}",
                headers=hdrs,
                json={},
                timeout=10,
            )
            console.print(f"  [{odul_yol}] -> {r_claim.status_code}")
            if r_claim.status_code in (200, 201, 204):
                break

        time.sleep(0.8)

    console.print("\n[green]Gorev deneme turu tamamlandi.[/green]")
    input("\nDevam etmek icin Enter'a basin...")


def hesap_aktif() -> None:
    temizle()
    console.print(
        Panel(
            "[bold red]HESAP AKTIF GOSTERME[/bold red]\n"
            "[white]Secilen hesabi cevrimici ('online') gosterir ve durumunu '/cheatbloxFree' yapar.[/white]",
            border_style="red",
        )
    )

    veriler = token_oku()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    tok = hesap["token"]
    ok = durum_ayarla(tok, "/cheatbloxFree")
    if ok:
        console.print("[green]Hesap durumu '/cheatbloxFree' olarak guncellendi ve aktif isaretlendi.[/green]")
    else:
        console.print("[red]Durum guncellenemedi. Token veya API kisitlamalarini kontrol edin.[/red]")

    try:
        sn = int(input("Aktif tutma suresi (saniye, cikmak icin 0): ").strip())
    except ValueError:
        sn = 0

    if sn > 0:
        console.print(f"[cyan]{sn} saniye boyunca hesap aktif tutuluyor... (Durdurmak icin Ctrl+C)[/cyan]")
        try:
            for _ in range(sn):
                hesap_bilgi(tok)
                time.sleep(1)
        except KeyboardInterrupt:
            console.print("\n[yellow]Aktif tutma islemi durduruldu.[/yellow]")

    input("\nDevam etmek icin Enter'a basin...")


def owo_kas() -> None:
    temizle()
    console.print(
        Panel(
            "[bold red]OWO KASMA MODULU[/bold red]\n"
            "[white]Her 60 saniyede bir once 'owo cf 1' gonderir,\n"
            "sonraki 60 saniyede 1 ile 100000 arasinda rastgele tutarla 'owo cf <miktar>' yazar.[/white]",
            border_style="red",
        )
    )

    veriler = token_oku()
    hesap = hesap_sec(veriler)
    if not hesap:
        return

    kanal_id = input("Komutlarin gonderilecegi Kanal ID: ").strip()
    if not kanal_id.isdigit():
        console.print("[red]Kanal ID sadece rakamlardan olusmalidir.[/red]")
        time.sleep(1.1)
        return

    hdrs = basliklar(hesap["token"])
    url = f"{API_BASE}/channels/{kanal_id}/messages"
    tur = 1

    console.print(
        f"\n[green]OwO dongusu baslatildi (Kanal: {kanal_id}). Durdurmak icin Ctrl+C basin.[/green]\n"
    )

    try:
        while True:
            # 1. Adim: owo cf 1
            msg1 = "owo cf 1"
            r1 = requests.post(url, headers=hdrs, json={"content": msg1}, timeout=10)
            console.print(f"[cyan][Tur {tur} - Adim 1][/cyan] '{msg1}' gonderildi -> Durum: {r1.status_code}")

            console.print("[dim]60 saniye bekleniyor...[/dim]")
            time.sleep(60)

            # 2. Adim: 1 - 100000 arasi rastgele tutar ile owo cf <miktar>
            rastgele_miktar = random.randint(1, 100000)
            msg2 = f"owo cf {rastgele_miktar}"
            r2 = requests.post(url, headers=hdrs, json={"content": msg2}, timeout=10)
            console.print(f"[cyan][Tur {tur} - Adim 2][/cyan] '{msg2}' gonderildi -> Durum: {r2.status_code}")

            console.print("[dim]Sonraki tur icin 60 saniye bekleniyor...[/dim]")
            time.sleep(60)
            tur += 1
    except KeyboardInterrupt:
        console.print("\n[yellow]OwO kasma dongusu durduruldu.[/yellow]")
        input("\nDevam etmek icin Enter'a basin...")


def menu() -> None:
    acilis_animasyonu()
    while True:
        temizle()
        veriler = token_oku()
        console.print(
            Panel(
                f"[bold red]CHEAT BLOX FREE TOOLS[/bold red]\n"
                f"[white]Kayitli Hesap: {len(veriler)} | Varsayilan Durum: /cheatbloxFree[/white]",
                border_style="red",
            )
        )
        console.print("[1] Self - Bot (Eski Kanallari Silip Sunucu Kopyala)")
        console.print("[2] Orbs Kasma (Coklu Yontem Denemesi)")
        console.print("[3] Hesap Aktif Gosterme")
        console.print("[4] Token Yonetimi (Ekle / Kaldir)")
        console.print("[5] OwO Kas (1dk 'owo cf 1' -> 1dk 'owo cf <1-100000>')")
        console.print("[0] Cikis")

        secim = input("\nYapmak istediginiz islemi secin: ").strip()
        if secim == "1":
            sunucu_kopyala()
        elif secim == "2":
            orbs_kas()
        elif secim == "3":
            hesap_aktif()
        elif secim == "4":
            token_menusu()
        elif secim == "5":
            owo_kas()
        elif secim == "0":
            console.print("[bold red]Program kapatiliyor...[/bold red]")
            sys.exit(0)
        else:
            console.print("[red]Gecersiz secim. Lutfen menudeki numaralardan birini girin.[/red]")
            time.sleep(1)


if __name__ == "__main__":
    menu()
    
