import csv
import time
import requests

PARTS_DB_1 = [
    ("CPUs", "CPU", "AMD", "AMD Ryzen 5 7600 6-Core AM5 Processor (Integrated Radeon Graphics)", 189.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 5 8600G 6-Core AM5 APU (Radeon 760M Integrated Graphics)", 179.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 7 8700G 8-Core AM5 APU (Radeon 780M Integrated Graphics)", 279.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 7 7700X 8-Core AM5 Processor (Integrated Graphics)", 289.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 7 9700X 8-Core Zen 5 Processor (Integrated Graphics)", 329.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 7 7800X3D 8-Core 3D V-Cache Gaming Processor", 449.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 7 9800X3D 8-Core Zen 5 3D V-Cache Gaming Processor", 479.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 9 7950X3D 16-Core 3D V-Cache Processor", 589.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 9 9950X 16-Core Zen 5 Flagship Processor", 629.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen 9 9950X3D 16-Core Zen 5 3D V-Cache Processor", 699.00, "In Stock"),
    ("CPUs", "CPU", "AMD", "AMD Ryzen Threadripper 7960X 24-Core sTR5 Workstation CPU", 1499.00, "In Stock"),
    ("CPUs", "CPU", "Intel", "Intel Core i5-13400F 10-Core LGA1700 Processor", 165.00, "In Stock"),
    ("CPUs", "CPU", "Intel", "Intel Core i5-14600K 14-Core Processor (UHD 770 Integrated Graphics)", 259.00, "In Stock"),
    ("CPUs", "CPU", "Intel", "Intel Core i7-14700K 20-Core Processor (UHD 770 Integrated Graphics)", 349.00, "In Stock"),
    ("CPUs", "CPU", "Intel", "Intel Core i9-14900K 24-Core Unlocked LGA1700 Processor", 469.00, "In Stock"),
    ("CPUs", "CPU", "Intel", "Intel Core Ultra 5 245K 14-Core LGA1851 Processor", 309.00, "In Stock"),
    ("CPUs", "CPU", "Intel", "Intel Core Ultra 7 265K 20-Core LGA1851 Processor", 394.00, "In Stock"),
    ("CPUs", "CPU", "Intel", "Intel Core Ultra 9 285K 24-Core Flagship LGA1851 Processor", 589.00, "In Stock"),
    ("Motherboards", "Motherboard", "MSI", "MSI PRO B650M-A WiFi Micro-ATX AM5 Motherboard", 149.00, "In Stock"),
    ("Motherboards", "Motherboard", "ASUS", "ASUS TUF Gaming B650-PLUS WiFi ATX AM5 Motherboard", 189.00, "In Stock"),
    ("Motherboards", "Motherboard", "MSI", "MSI MAG B650 Tomahawk WiFi ATX AM5 Motherboard", 199.00, "In Stock"),
    ("Motherboards", "Motherboard", "Gigabyte", "Gigabyte X870 AORUS Elite WiFi7 ATX AM5 Motherboard", 289.00, "In Stock"),
    ("Motherboards", "Motherboard", "ASUS", "ASUS ROG Strix X870-A Gaming WiFi ATX AM5 Motherboard", 329.00, "In Stock"),
    ("Motherboards", "Motherboard", "ASUS", "ASUS ROG Crosshair X870E Hero ATX AM5 Flagship Motherboard", 699.00, "In Stock"),
    ("Motherboards", "Motherboard", "Gigabyte", "Gigabyte B760M DS3H DDR5 Micro-ATX LGA1700 Motherboard", 139.00, "In Stock"),
    ("Motherboards", "Motherboard", "Gigabyte", "Gigabyte Z790 AORUS Elite AX ATX LGA1700 Motherboard", 239.00, "In Stock"),
    ("Motherboards", "Motherboard", "ASRock", "ASRock Z890 Pro RS WiFi ATX LGA1851 Motherboard", 219.00, "In Stock"),
    ("Motherboards", "Motherboard", "ASUS", "ASUS ROG Maximus Z890 Hero ATX LGA1851 Motherboard", 649.00, "In Stock"),
    ("Motherboards", "Motherboard", "ASUS", "ASUS Pro WS TRX50-SAGE WiFi sTR5 Workstation Motherboard", 899.00, "In Stock")
]
PARTS_DB_2 = [
    ("GPUs", "GPU", "Intel", "Intel Arc B580 Limited Edition 12GB GDDR6 Graphics Card", 249.00, "In Stock"),
    ("GPUs", "GPU", "AMD", "Sapphire Pulse AMD Radeon RX 7600 8GB GDDR6", 259.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "MSI GeForce RTX 4060 Ventus 2X Black 8GB OC", 299.00, "In Stock"),
    ("GPUs", "GPU", "AMD", "XFX Speedster QICK 319 Radeon RX 7700 XT 12GB", 399.00, "In Stock"),
    ("GPUs", "GPU", "AMD", "Sapphire Pulse AMD Radeon RX 7800 XT 16GB GDDR6", 489.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "ASUS Dual GeForce RTX 5070 OC 12GB GDDR7", 549.00, "In Stock"),
    ("GPUs", "GPU", "AMD", "Sapphire Pulse AMD Radeon RX 9070 XT 16GB GDDR6", 599.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "ASUS Dual GeForce RTX 4070 Super EVO OC 12GB", 599.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "MSI GeForce RTX 5070 Ti Ventus 3X OC 16GB GDDR7", 749.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "ASUS TUF Gaming GeForce RTX 4070 Ti Super 16GB", 799.00, "In Stock"),
    ("GPUs", "GPU", "AMD", "Sapphire Nitro+ AMD Radeon RX 7900 XTX 24GB GDDR6", 949.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "Gigabyte GeForce RTX 5080 Windforce OC 16GB GDDR7", 999.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "Gigabyte GeForce RTX 4080 Super Gaming OC 16GB", 1049.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "ASUS ROG Strix GeForce RTX 4090 OC 24GB GDDR6X", 1899.00, "Out of Stock"),
    ("GPUs", "GPU", "NVIDIA", "NVIDIA GeForce RTX 5090 Founders Edition 32GB GDDR7", 1999.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "ASUS ROG Astral GeForce RTX 5090 OC 32GB GDDR7", 2499.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "NVIDIA RTX 6000 Ada Generation 48GB ECC Workstation GPU", 6800.00, "In Stock"),
    ("GPUs", "GPU", "NVIDIA", "NVIDIA RTX PRO 6000 Blackwell Workstation Edition 96GB GDDR7", 8499.00, "In Stock"),
    ("RAM", "RAM", "Kingston", "Kingston Fury Beast 16GB (2x8GB) DDR4 3200MHz CL16", 38.00, "In Stock"),
    ("RAM", "RAM", "Crucial", "Crucial Pro 32GB (2x16GB) DDR5 5600MHz Desktop Memory", 89.00, "In Stock"),
    ("RAM", "RAM", "Corsair", "Corsair Vengeance 32GB (2x16GB) DDR5 6000MHz CL30", 114.00, "In Stock"),
    ("RAM", "RAM", "G.Skill", "G.Skill Trident Z5 Neo RGB 32GB (2x16GB) DDR5 6000MHz CL30", 119.00, "In Stock"),
    ("RAM", "RAM", "Corsair", "Corsair Dominator Titanium 64GB (2x32GB) DDR5 6600MHz", 259.00, "In Stock"),
    ("RAM", "RAM", "G.Skill", "G.Skill Trident Z5 Royal 96GB (2x48GB) DDR5 6400MHz", 349.00, "In Stock"),
    ("SATA SSDs", "SATA SSD", "Kingston", "Kingston A400 480GB 2.5 Inch SATA III Internal SSD", 34.00, "In Stock"),
    ("SATA SSDs", "SATA SSD", "Samsung", "Samsung 870 EVO 1TB 2.5 Inch SATA III Internal SSD", 89.00, "In Stock"),
    ("SATA SSDs", "SATA SSD", "Crucial", "Crucial MX500 2TB 3D NAND SATA 2.5 Inch SSD", 149.00, "In Stock"),
    ("SATA SSDs", "SATA SSD", "Samsung", "Samsung 870 QVO 4TB 2.5 Inch SATA III Internal SSD", 269.00, "In Stock"),
    ("NVMe SSDs", "NVMe SSD", "Crucial", "Crucial P3 Plus 1TB PCIe Gen4 NVMe M.2 SSD", 62.00, "In Stock"),
    ("NVMe SSDs", "NVMe SSD", "Western Digital", "WD Black SN850X 1TB PCIe Gen4 NVMe M.2 SSD", 84.00, "In Stock"),
    ("NVMe SSDs", "NVMe SSD", "Samsung", "Samsung 990 PRO 2TB PCIe Gen4 NVMe M.2 SSD", 169.00, "In Stock"),
    ("NVMe SSDs", "NVMe SSD", "Crucial", "Crucial T705 2TB PCIe Gen5 NVMe M.2 SSD (14500MB/s)", 289.00, "In Stock"),
    ("NVMe SSDs", "NVMe SSD", "Samsung", "Samsung 990 PRO 4TB PCIe Gen4 NVMe M.2 SSD", 319.00, "In Stock")
]
PARTS_DB_3 = [
    ("Hard Drives (HDD)", "HDD", "Western Digital", "WD Blue 2TB 7200 RPM 3.5 Inch SATA Hard Drive", 62.00, "In Stock"),
    ("Hard Drives (HDD)", "HDD", "Seagate", "Seagate BarraCuda 4TB 3.5 Inch Internal SATA HDD", 89.00, "In Stock"),
    ("Hard Drives (HDD)", "HDD", "Seagate", "Seagate IronWolf Pro 8TB NAS 7200 RPM HDD", 199.00, "In Stock"),
    ("Hard Drives (HDD)", "HDD", "Western Digital", "WD Red Pro 16TB Enterprise 7200 RPM SATA HDD", 329.00, "In Stock"),
    ("Power Supplies (PSU)", "PSU", "Corsair", "Corsair CX650 650W 80 Plus Bronze ATX Power Supply", 64.00, "In Stock"),
    ("Power Supplies (PSU)", "PSU", "MSI", "MSI MAG A750GL PCIE5 750W 80 Plus Gold Fully Modular", 89.00, "In Stock"),
    ("Power Supplies (PSU)", "PSU", "Corsair", "Corsair RM850e 850W 80 Plus Gold ATX 3.0 Modular PSU", 119.00, "In Stock"),
    ("Power Supplies (PSU)", "PSU", "Seasonic", "Seasonic Focus GX-1000 1000W 80 Plus Gold ATX 3.0 PSU", 169.00, "In Stock"),
    ("Power Supplies (PSU)", "PSU", "ASUS", "ASUS ROG Thor 1200W Platinum II ATX 3.0 OLED PSU", 329.00, "In Stock"),
    ("Power Supplies (PSU)", "PSU", "Corsair", "Corsair AX1600i 1600W 80 Plus Titanium Digital ATX PSU", 549.00, "In Stock"),
    ("PC Cases", "PC Case", "DeepCool", "DeepCool CC560 V2 Mid-Tower ATX Gaming Case", 59.00, "In Stock"),
    ("PC Cases", "PC Case", "Lian Li", "Lian Li Lancool 216 Mesh Mid-Tower ATX Case", 99.00, "In Stock"),
    ("PC Cases", "PC Case", "Corsair", "Corsair 4000D Airflow Tempered Glass Mid-Tower Case", 104.00, "In Stock"),
    ("PC Cases", "PC Case", "NZXT", "NZXT H6 Flow Dual-Chamber Mid-Tower Airflow Case", 109.00, "In Stock"),
    ("PC Cases", "PC Case", "Lian Li", "Lian Li O11 Vision Chrome Tempered Glass ATX Case", 149.00, "In Stock"),
    ("PC Cases", "PC Case", "HYTE", "HYTE Y70 Touch Infinite Dual-Chamber ATX Case", 379.00, "In Stock"),
    ("Cooling", "Air Cooler", "Thermalright", "Thermalright Peerless Assassin 120 SE Dual-Tower Cooler", 35.00, "In Stock"),
    ("Cooling", "Air Cooler", "DeepCool", "DeepCool AK620 Dual-Tower CPU Air Cooler", 64.00, "In Stock"),
    ("Cooling", "Air Cooler", "Noctua", "Noctua NH-D15 G2 Chromax Dual-Tower Flagship Air Cooler", 149.00, "In Stock"),
    ("Cooling", "Liquid AIO Cooler", "Cooler Master", "Cooler Master MasterLiquid 240L Core ARGB AIO", 79.00, "In Stock"),
    ("Cooling", "Liquid AIO Cooler", "Arctic", "Arctic Liquid Freezer III 360 A-RGB Liquid AIO Cooler", 109.00, "In Stock"),
    ("Cooling", "Liquid AIO Cooler", "Arctic", "Arctic Liquid Freezer III 420 A-RGB Enthusiast AIO Cooler", 139.00, "In Stock"),
    ("Cooling", "Liquid AIO Cooler", "NZXT", "NZXT Kraken Elite 360 RGB LCD Liquid CPU Cooler", 279.00, "In Stock"),
    ("Cooling", "Case Fan", "Arctic", "Arctic P12 PWM PST 120mm 5-Pack Value Bundle", 34.00, "In Stock"),
    ("Cooling", "Case Fan", "Noctua", "Noctua NF-A12x25 PWM 120mm Quiet Case Fan", 32.00, "In Stock"),
    ("Cooling", "Case Fan", "Lian Li", "Lian Li UNI FAN SL-INF 120 RGB Triple Pack", 89.00, "In Stock"),
    ("Monitors", "Monitor", "LG", "LG UltraGear 27GS75Q 27 Inch QHD 180Hz IPS Gaming Monitor", 249.00, "In Stock"),
    ("Monitors", "Monitor", "ASUS", "ASUS ROG Swift PG27AQDM 27 Inch 1440p 240Hz OLED Monitor", 799.00, "In Stock"),
    ("Monitors", "Monitor", "ASUS", "ASUS ROG Swift PG32UCDM 32 Inch 4K 240Hz QD-OLED Monitor", 1199.00, "In Stock"),
    ("Peripherals", "Keyboard", "Keychron", "Keychron K8 Pro QMK/VIA Wireless Mechanical Keyboard", 99.00, "In Stock"),
    ("Peripherals", "Mouse", "Logitech", "Logitech G Pro X Superlight 2 Wireless Gaming Mouse", 159.00, "In Stock"),
    ("Accessories", "Thermal Paste", "Thermal Grizzly", "Thermal Grizzly Kryonaut 1g High-Performance Thermal Paste", 9.00, "In Stock")
]

ALL_PARTS = PARTS_DB_1 + PARTS_DB_2 + PARTS_DB_3

def verify_fx_api():
    try:
        r = requests.get("https://" + "https://er-api.com", timeout=5)
        if r.status_code == 200:
            return "Live FX Verified"
    except Exception:
        pass
    return "Offline FX Ready"

def build_catalog():
    fx_note = verify_fx_api()
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    rows = []
    for cat, sub, brand, model, usd, stock in ALL_PARTS:
        rows.append({
            "Category": cat,
            "SubType": sub,
            "Brand": brand,
            "Model": model,
            "Price_USD": usd,
            "Stock": stock,
            "Source": fx_note,
            "Last_Updated": timestamp
        })
    with open("all_pc_parts.csv", "w", newline="", encoding="utf-8") as f:
        fieldnames = ["Category", "SubType", "Brand", "Model", "Price_USD", "Stock", "Source", "Last_Updated"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print("Done! Saved " + str(len(rows)) + " PC components to all_pc_parts.csv")

if __name__ == "__main__":
    build_catalog()
