import subprocess
import sys

STANDAARD_IP = "xxx.xxx.x.x:5555"

KLEUR_VLAGGEN = {
    "-r": "rood",
    "-o": "oranje",
    "-b": "blauw",
    "-g": "geel",
    "-w": "wit",
    "-p": "paars",
}

def stuur(tekst, kleur="groen", speak=False, ip=STANDAARD_IP):
    """Stuurt een zwevend tekstbericht (en optioneel spraak) naar Android TV."""
    if ":" not in ip:
        ip = f"{ip}:5555"
    
    subprocess.run(["adb", "connect", ip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    veilige_tekst = tekst.replace('"', '\\"')
    spreek_vlag = "ja" if speak else "nee"
    shell_cmd = f'am start -n nl.vigo.tvtoast/.MainActivity --es kleur "{kleur}" --es speak "{spreek_vlag}" --es tekst "{veilige_tekst}"'
    
    resultaat = subprocess.run(["adb", "-s", ip, "shell", shell_cmd], capture_output=True, text=True)
    if resultaat.returncode != 0:
        raise RuntimeError(f"Fout bij sturen naar tv: {resultaat.stderr.strip()}")

def cli():
    """Terminal commando: tvprint [-r|-o|-b|-g|-w|-p] [-speak] [--ip IP] jouw bericht"""
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print("Gebruik: tvprint [-r|-o|-b|-g|-w|-p] [-speak] [--ip xxx.xxx.x.x] <tekst>")
        return

    kleur = "groen"
    speak = False
    ip = STANDAARD_IP

    # Lees alle opties in willekeurige volgorde uit
    while args and (args[0] in KLEUR_VLAGGEN or args[0] in ("-speak", "--ip")):
        optie = args.pop(0)
        if optie in KLEUR_VLAGGEN:
            kleur = KLEUR_VLAGGEN[optie]
        elif optie == "-speak":
            speak = True
        elif optie == "--ip" and args:
            ip = args.pop(0)

    tekst = " ".join(args)
    if not tekst:
        print("Geef een tekst op om te sturen!")
        return

    stuur(tekst, kleur=kleur, speak=speak, ip=ip)
    print(f"[TV] ({kleur}{', spraak' if speak else ''}) -> {tekst}")
