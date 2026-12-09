import os
import sys
import re
import xml.etree.ElementTree as ET

def parse_manifest(src_dir):
    manifest_path = os.path.join(src_dir, "AndroidManifest.xml")
    info = {
        "package": "tidak_diketahui",
        "activities": [],
        "permissions": []
    }
    if not os.path.exists(manifest_path):
        return info

    try:
        tree = ET.parse(manifest_path)
        root = tree.getroot()
        info["package"] = root.attrib.get("package", "tidak_diketahui")
        android_ns = "{http://schemas.android.com/apk/res/android}"

        for perm in root.findall("uses-permission"):
            name = perm.attrib.get(f"{android_ns}name", "")
            if name:
                info["permissions"].append(name.split(".")[-1])

        app = root.find("application")
        if app is not None:
            for act in app.findall("activity"):
                name = act.attrib.get(f"{android_ns}name", "")
                if name:
                    info["activities"].append(name.split(".")[-1])
    except Exception as e:
        info["error"] = str(e)
    return info

def parse_colors(src_dir):
    colors_path = os.path.join(src_dir, "res", "values", "colors.xml")
    colors = {}
    if not os.path.exists(colors_path):
        return colors

    try:
        tree = ET.parse(colors_path)
        for color in tree.getroot().findall("color"):
            name = color.attrib.get("name", "")
            val = (color.text or "").strip()
            if val.startswith("#") and any(k in name.lower() for k in [
                "primary", "accent", "bg", "background", "drawer", "dock", "hotseat", "tab", "indicator", "text"
            ]):
                colors[name] = val
    except Exception:
        pass
    return dict(list(colors.items())[:25])

def parse_dimens(src_dir):
    dimens_path = os.path.join(src_dir, "res", "values", "dimens.xml")
    dimens = {}
    if not os.path.exists(dimens_path):
        return dimens

    try:
        tree = ET.parse(dimens_path)
        for dim in tree.getroot().findall("dimen"):
            name = dim.attrib.get("name", "")
            val = (dim.text or "").strip()
            if any(k in name.lower() for k in [
                "grid", "icon", "hotseat", "dock", "margin", "padding", "tab", "height", "radius", "indicator"
            ]):
                dimens[name] = val
    except Exception:
        pass
    return dict(list(dimens.items())[:30])

def scan_animations(src_dir):
    anim_details = []
    for folder in ["anim", "animator"]:
        anim_dir = os.path.join(src_dir, "res", folder)
        if not os.path.exists(anim_dir):
            continue
        for fname in sorted(os.listdir(anim_dir)):
            if not fname.endswith(".xml"):
                continue
            fpath = os.path.join(anim_dir, fname)
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                durations = re.findall(r'android:duration="([^"]+)"', content)
                interpolators = re.findall(r'android:interpolator="([^"]+)"', content)
                if durations or interpolators:
                    anim_details.append(
                        f"- `{fname}`: durasi={durations if durations else 'default'}, interpolator={interpolators if interpolators else 'default'}"
                    )
            except Exception:
                continue
    return anim_details[:35]

def scan_layouts(src_dir):
    layout_dir = os.path.join(src_dir, "res", "layout")
    key_layouts = []
    widgets_found = set()
    if not os.path.exists(layout_dir):
        return key_layouts, []

    target_widgets = [
        "ViewPager2", "ViewPager", "RecyclerView", "TabLayout",
        "HorizontalScrollView", "GridView", "DrawerLayout", "CardView"
    ]

    for fname in sorted(os.listdir(layout_dir)):
        if not fname.endswith(".xml"):
            continue
        fpath = os.path.join(layout_dir, fname)
        try:
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            for w in target_widgets:
                if w in content:
                    widgets_found.add(w)
            if any(k in fname.lower() for k in [
                "launcher", "workspace", "hotseat", "dock", "drawer", "all_apps", "folder", "tab", "home"
            ]):
                key_layouts.append(fname)
        except Exception:
            continue

    return key_layouts[:30], sorted(list(widgets_found))

def check_libs(src_dir):
    lib_dir = os.path.join(src_dir, "lib")
    archs = []
    native_libs = []
    if os.path.exists(lib_dir):
        archs = os.listdir(lib_dir)
        for a in archs:
            p = os.path.join(lib_dir, a)
            if os.path.isdir(p):
                native_libs.extend(os.listdir(p))
    return archs, sorted(list(set(native_libs)))

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 scanner.py <decoded_src_dir> <output_dir>")
        sys.exit(1)

    src_dir = sys.argv[1]
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)

    manifest = parse_manifest(src_dir)
    colors = parse_colors(src_dir)
    dimens = parse_dimens(src_dir)
    anims = scan_animations(src_dir)
    layouts, widgets = scan_layouts(src_dir)
    archs, native_libs = check_libs(src_dir)

    report_path = os.path.join(out_dir, "PROMPT-CLONE-APP.txt")
    with open(report_path, "w", encoding="utf-8") as out:
        out.write("====================================================================\n")
        out.write("BLUEPRINT & PROMPT SPESIFIKASI APLIKASI (HASIL PEMINDAIAN OTOMATIS)\n")
        out.write("====================================================================\n\n")

        out.write("[1] SALIN TEKS PROMPT DI BAWAH INI UNTUK MEMBUAT APLIKASI TIRUAN:\n")
        out.write("--------------------------------------------------------------------\n")
        out.write(f"Buatkan aplikasi Android Kotlin baru yang meniru struktur, tata letak, dan perilaku dari aplikasi referensi ({manifest['package']}), menggunakan Package ID baru milik saya sendiri.\n\n")
        out.write("Spesifikasi Teknis & UI yang Wajib Diterapkan:\n")
        out.write(f"- Komponen Navigasi & Gulir Utama: Gunakan {', '.join(widgets) if widgets else 'RecyclerView + ViewPager2'} untuk memastikan transisi halaman dan daftar ikon berjalan mulus (60fps tanpa patah-patah).\n")
        if archs:
            out.write(f"- Dukungan Arsitektur CPU: Pastikan aplikasi berjalan ringan dan kompatibel penuh pada arsitektur {', '.join(archs)}.\n")
        if layouts:
            out.write(f"- Struktur Layar Utama (Layout): Bangun hierarki tampilan berdasarkan komponen kunci berikut: {', '.join(layouts[:12])}.\n")
        if colors:
            color_str = ", ".join([f"{k}={v}" for k, v in list(colors.items())[:10]])
            out.write(f"- Palet Warna Asli: Terapkan skema warna persis berikut: {color_str}.\n")
        if dimens:
            dimen_str = ", ".join([f"{k}={v}" for k, v in list(dimens.items())[:10]])
            out.write(f"- Ukuran & Jarak Elemen (Dimens): Gunakan proporsi ukuran berikut: {dimen_str}.\n")
        if anims:
            out.write("- Kurva Animasi & Efek Gulir Halus (Smooth Scroll): Terapkan konfigurasi durasi dan interpolator berikut agar rasa geserannya identik:\n")
            for a in anims[:10]:
                out.write(f"  {a}\n")
        out.write("\n--------------------------------------------------------------------\n\n")

        out.write("[2] RINCIAN LENGKAP HASIL BONGKARAN XML & MANIFEST\n")
        out.write("--------------------------------------------------------------------\n")
        out.write(f"Package Asli : {manifest['package']}\n")
        out.write(f"Arsitektur   : {', '.join(archs) if archs else 'Pure Java/Kotlin (Universal)'}\n")
        out.write(f"Native Libs  : {', '.join(native_libs) if native_libs else 'Tidak ada'}\n\n")

        out.write(">> Daftar Layar / Activity Utama:\n")
        for act in manifest["activities"][:25]:
            out.write(f"  - {act}\n")

        out.write("\n>> Daftar Izin (Permissions):\n")
        for perm in manifest["permissions"]:
            out.write(f"  - {perm}\n")

        out.write("\n>> Semua File Layout Penting:\n")
        for l in layouts:
            out.write(f"  - res/layout/{l}\n")

        out.write("\n>> Semua Animasi & Interpolator:\n")
        for a in anims:
            out.write(f"  {a}\n")

        out.write("\n>> Semua Dimensi & Ukuran Grid/Dock:\n")
        for k, v in dimens.items():
            out.write(f"  - {k}: {v}\n")

        out.write("\n>> Semua Kode Warna:\n")
        for k, v in colors.items():
            out.write(f"  - {k}: {v}\n")

    print(f"Selesai! Blueprint tersimpan di {report_path}")

if __name__ == "__main__":
    main()
