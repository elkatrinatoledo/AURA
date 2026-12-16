"""
course_art.py - AURA course illustrations
-----------------------------------------
Every one of the 30 course frames gets its OWN illustration, drawn as inline SVG
(no external image hosts, so nothing can 404 or look "invisible"). Each scene is a
main glyph that describes the course + two supporting glyphs, on a gradient that
uses that course's accent colors.
"""

W = "#FFFFFF"      # primary line colour
Y = "#FFD166"      # warm accent
C = "#5EE1F0"      # cool accent
P = "#FF8FB8"      # pink accent


def _mix(hex_a: str, hex_b: str, t: float) -> str:
    a = hex_a.lstrip("#")
    b = hex_b.lstrip("#")
    ra, ga, ba = (int(a[i:i + 2], 16) for i in (0, 2, 4))
    rb, gb, bb = (int(b[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (
        round(ra + (rb - ra) * t), round(ga + (gb - ga) * t), round(ba + (bb - ba) * t)
    )


def _s(width=3, color=W, fill="none"):
    return f'fill="{fill}" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"'


# ---------------------------------------------------------------------------
# GLYPHS - each is drawn in a 100 x 100 box
# ---------------------------------------------------------------------------
GLYPHS = {
    "laptop": f"""
        <rect x="18" y="22" width="64" height="44" rx="5" fill="rgba(255,255,255,.12)" {_s().split('fill="none" ')[1]}/>
        <path d="M27 35h16M27 45h28M27 55h20" {_s(3, Y)}/>
        <path d="M60 38l8 7-8 7" {_s(3, C)}/>
        <path d="M8 74h84l-7 9H15z" fill="{W}"/>""",
    "code": f"""
        <path d="M34 28L12 50l22 22M66 28l22 22-22 22" {_s(5)}/>
        <path d="M57 20L43 80" {_s(5, Y)}/>""",
    "network": f"""
        <path d="M50 50L20 22M50 50L80 22M50 50L20 78M50 50L80 78" {_s(2.6)}/>
        <circle cx="20" cy="22" r="8" fill="{Y}"/><circle cx="80" cy="22" r="8" fill="{C}"/>
        <circle cx="20" cy="78" r="8" fill="{C}"/><circle cx="80" cy="78" r="8" fill="{Y}"/>
        <circle cx="50" cy="50" r="13" fill="{W}"/><circle cx="50" cy="50" r="5" fill="#111827"/>""",
    "chart": f"""
        <path d="M14 84h74M14 84V16" {_s(3)}/>
        <rect x="24" y="56" width="12" height="28" rx="2" fill="{C}"/>
        <rect x="44" y="40" width="12" height="44" rx="2" fill="{W}"/>
        <rect x="64" y="24" width="12" height="60" rx="2" fill="{Y}"/>
        <path d="M22 44L42 30l18 8 22-20" {_s(3, P)}/>""",
    "scatter": f"""
        <path d="M14 84h74M14 84V16" {_s(3)}/>
        <circle cx="28" cy="68" r="5" fill="{C}"/><circle cx="40" cy="58" r="5" fill="{W}"/>
        <circle cx="52" cy="50" r="5" fill="{Y}"/><circle cx="62" cy="38" r="5" fill="{C}"/>
        <circle cx="74" cy="30" r="5" fill="{W}"/><circle cx="46" cy="70" r="4" fill="{P}"/>
        <path d="M20 74L82 24" {_s(2.4, Y)} stroke-dasharray="5 5"/>""",
    "shield": f"""
        <path d="M50 10l34 12v24c0 22-15 38-34 44C31 84 16 68 16 46V22z" fill="rgba(255,255,255,.14)" {_s().split('fill="none" ')[1]}/>
        <rect x="35" y="44" width="30" height="24" rx="4" fill="{W}"/>
        <path d="M41 44v-7a9 9 0 0118 0v7" {_s(4)}/>
        <circle cx="50" cy="55" r="3.6" fill="#111827"/><path d="M50 57v6" {_s(3, "#111827")}/>""",
    "binary": f"""
        <text x="6" y="34" font-family="JetBrains Mono,monospace" font-weight="700" font-size="17" fill="{C}">0110 1001</text>
        <text x="6" y="58" font-family="JetBrains Mono,monospace" font-weight="700" font-size="17" fill="{W}" opacity=".85">1011 0010</text>
        <text x="6" y="82" font-family="JetBrains Mono,monospace" font-weight="700" font-size="17" fill="{Y}">0101 1100</text>""",
    "dashboard": f"""
        <rect x="10" y="16" width="80" height="58" rx="6" fill="rgba(255,255,255,.12)" {_s().split('fill="none" ')[1]}/>
        <path d="M10 28h80" {_s(2.6)}/>
        <circle cx="18" cy="22" r="2" fill="{P}"/><circle cx="25" cy="22" r="2" fill="{Y}"/><circle cx="32" cy="22" r="2" fill="{C}"/>
        <rect x="18" y="52" width="9" height="16" rx="1.5" fill="{C}"/><rect x="32" y="44" width="9" height="24" rx="1.5" fill="{W}"/>
        <rect x="46" y="36" width="9" height="32" rx="1.5" fill="{Y}"/>
        <circle cx="72" cy="52" r="12" {_s(5, P)}/>
        <path d="M30 86h40" {_s(3)}/>""",
    "database": f"""
        <ellipse cx="50" cy="24" rx="28" ry="10" fill="{W}"/>
        <path d="M22 24v52c0 6 12.5 11 28 11s28-5 28-11V24" fill="rgba(255,255,255,.14)" {_s().split('fill="none" ')[1]}/>
        <path d="M22 42c0 6 12.5 11 28 11s28-5 28-11M22 60c0 6 12.5 11 28 11s28-5 28-11" {_s(3, C)}/>""",
    "gamepad": f"""
        <path d="M26 30h48c10 0 16 8 18 22l3 18c1 8-8 12-14 6L70 66H30L19 76c-6 6-15 2-14-6l3-18c2-14 8-22 18-22z" fill="rgba(255,255,255,.14)" {_s().split('fill="none" ')[1]}/>
        <path d="M30 42v14M23 49h14" {_s(4, W)}/>
        <circle cx="68" cy="43" r="4" fill="{Y}"/><circle cx="76" cy="51" r="4" fill="{C}"/>
        <circle cx="60" cy="51" r="4" fill="{P}"/><circle cx="68" cy="59" r="4" fill="{W}"/>""",
    "play": f"""
        <rect x="10" y="20" width="80" height="56" rx="8" fill="rgba(255,255,255,.12)" {_s().split('fill="none" ')[1]}/>
        <path d="M43 36v24l22-12z" fill="{W}"/>
        <path d="M20 86h60" {_s(4, Y)}/><circle cx="46" cy="86" r="4" fill="{W}"/>""",
    "bridge": f"""
        <path d="M6 66h88" {_s(5)}/>
        <path d="M14 66C28 22 72 22 86 66" {_s(4, Y)}/>
        <path d="M26 66V42M38 66V32M50 66V29M62 66V32M74 66V42" {_s(2.4, C)}/>
        <path d="M18 66v18M82 66v18" {_s(5)}/>
        <path d="M2 88c12-5 20 5 32 0s20 5 32 0 20 5 32 0" {_s(2.4, C)}/>""",
    "gears": f"""
        <circle cx="38" cy="56" r="20" fill="none" stroke="{W}" stroke-width="10" stroke-dasharray="7.2 7.2"/>
        <circle cx="38" cy="56" r="14" fill="rgba(255,255,255,.14)" stroke="{W}" stroke-width="3"/>
        <circle cx="38" cy="56" r="5" fill="{W}"/>
        <circle cx="72" cy="30" r="14" fill="none" stroke="{Y}" stroke-width="8" stroke-dasharray="5.5 5.5"/>
        <circle cx="72" cy="30" r="9" fill="rgba(255,255,255,.14)" stroke="{Y}" stroke-width="3"/>
        <circle cx="72" cy="30" r="3" fill="{Y}"/>""",
    "bolt": f"""
        <path d="M58 6L22 56h24l-6 38 38-52H54z" fill="{Y}" {_s(3, W).split('fill="none" ')[0]}/>
        <path d="M58 6L22 56h24l-6 38 38-52H54z" {_s(3, W)}/>""",
    "circuit": f"""
        <rect x="32" y="32" width="36" height="36" rx="5" fill="rgba(255,255,255,.14)" {_s().split('fill="none" ')[1]}/>
        <rect x="42" y="42" width="16" height="16" rx="2" fill="{C}"/>
        <path d="M40 32V14M50 32V8M60 32V14M40 68v18M50 68v24M60 68v18M32 40H14M32 50H8M32 60H14M68 40h18M68 50h24M68 60h18" {_s(3)}/>
        <circle cx="40" cy="12" r="3" fill="{Y}"/><circle cx="14" cy="60" r="3" fill="{Y}"/><circle cx="86" cy="40" r="3" fill="{Y}"/>""",
    "skyline": f"""
        <path d="M6 88h88" {_s(4)}/>
        <rect x="12" y="46" width="20" height="42" rx="2" fill="rgba(255,255,255,.16)" {_s(2.6).split('fill="none" ')[1]}/>
        <rect x="36" y="22" width="24" height="66" rx="2" fill="rgba(255,255,255,.22)" {_s(2.6).split('fill="none" ')[1]}/>
        <rect x="64" y="38" width="22" height="50" rx="2" fill="rgba(255,255,255,.16)" {_s(2.6).split('fill="none" ')[1]}/>
        <path d="M42 34h12M42 46h12M42 58h12M42 70h12M18 56h8M18 68h8M70 48h10M70 60h10M70 72h10" {_s(2.6, Y)}/>""",
    "blueprint": f"""
        <rect x="8" y="14" width="84" height="68" rx="5" fill="rgba(255,255,255,.1)" {_s(2.6).split('fill="none" ')[1]}/>
        <path d="M22 70V42l20-14 20 14v28zM42 70V54h10v16M30 50h8M52 50h8" {_s(3, C)}/>
        <path d="M70 26l10 10M80 26L70 36" {_s(2.6, Y)}/>
        <path d="M14 90l10-14M30 90l-6-14M24 76l-4-2" {_s(3, W)}/>
        <path d="M66 62h20M66 70h14" {_s(2.4, W)}/>""",
    "sofa": f"""
        <path d="M18 44c0-8 5-12 12-12h40c7 0 12 4 12 12v14H18z" fill="rgba(255,255,255,.16)" {_s().split('fill="none" ')[1]}/>
        <path d="M8 52c0-6 5-8 9-6 4 3 4 8 4 12v8M92 52c0-6-5-8-9-6-4 3-4 8-4 12v8" {_s(4)}/>
        <rect x="14" y="58" width="72" height="16" rx="6" fill="{W}"/>
        <path d="M22 74v8M78 74v8" {_s(4)}/>
        <path d="M84 8v22M76 8h16l-3 12H79z" {_s(3, Y)}/>""",
    "chair": f"""
        <path d="M34 14h32l-4 34H38z" fill="rgba(255,255,255,.16)" {_s().split('fill="none" ')[1]}/>
        <rect x="30" y="48" width="40" height="10" rx="4" fill="{W}"/>
        <path d="M34 58l-8 28M66 58l8 28M42 58v28M58 58v28" {_s(4)}/>
        <path d="M82 14v72M78 14h8M78 86h8" {_s(2.2, Y)}/>
        <path d="M14 94h72M14 90v8M86 90v8" {_s(2.2, C)}/>""",
    "camera": f"""
        <rect x="8" y="30" width="84" height="52" rx="9" fill="rgba(255,255,255,.14)" {_s().split('fill="none" ')[1]}/>
        <path d="M32 30l6-10h24l6 10" {_s(3.4)}/>
        <circle cx="50" cy="56" r="17" {_s(4, C)}/><circle cx="50" cy="56" r="8" fill="{W}"/>
        <circle cx="79" cy="42" r="3" fill="{Y}"/>""",
    "palette": f"""
        <path d="M50 10C26 10 8 28 8 50s18 40 40 40c8 0 10-6 7-11-4-6 0-13 8-13h13c11 0 24-6 24-18C100 28 78 10 50 10z" fill="rgba(255,255,255,.14)" {_s(3.4).split('fill="none" ')[1]}/>
        <circle cx="28" cy="46" r="6" fill="{Y}"/><circle cx="42" cy="28" r="6" fill="{P}"/>
        <circle cx="62" cy="28" r="6" fill="{C}"/><circle cx="76" cy="46" r="6" fill="{W}"/>""",
    "mic": f"""
        <rect x="36" y="8" width="28" height="46" rx="14" fill="{W}"/>
        <path d="M24 44c0 16 11 26 26 26s26-10 26-26M50 70v18M36 90h28" {_s(4)}/>
        <path d="M30 22h8M30 30h8M62 22h8M62 30h8" {_s(2.4, "#111827")}/>
        <path d="M10 30c-4 8-4 16 0 24M90 30c4 8 4 16 0 24" {_s(3.4, Y)}/>""",
    "bubbles": f"""
        <path d="M10 16h50a6 6 0 016 6v26a6 6 0 01-6 6H34l-12 12V54h-12a6 6 0 01-6-6V22a6 6 0 016-6z" fill="rgba(255,255,255,.16)" {_s().split('fill="none" ')[1]}/>
        <path d="M18 28h34M18 38h22" {_s(3, W)}/>
        <path d="M70 40h20a6 6 0 016 6v20a6 6 0 01-6 6h-6v10L72 72h-2a6 6 0 01-6-6" fill="{C}" opacity=".9"/>""",
    "calculator": f"""
        <rect x="22" y="8" width="56" height="84" rx="8" fill="rgba(255,255,255,.14)" {_s().split('fill="none" ')[1]}/>
        <rect x="30" y="16" width="40" height="18" rx="3" fill="{C}"/>
        <path d="M33 28h10" {_s(3, "#111827")}/>
        <circle cx="36" cy="48" r="4" fill="{W}"/><circle cx="50" cy="48" r="4" fill="{W}"/><circle cx="64" cy="48" r="4" fill="{Y}"/>
        <circle cx="36" cy="62" r="4" fill="{W}"/><circle cx="50" cy="62" r="4" fill="{W}"/><circle cx="64" cy="62" r="4" fill="{Y}"/>
        <circle cx="36" cy="76" r="4" fill="{W}"/><circle cx="50" cy="76" r="4" fill="{W}"/><circle cx="64" cy="76" r="4" fill="{P}"/>""",
    "coins": f"""
        <ellipse cx="38" cy="74" rx="26" ry="9" fill="{Y}"/><path d="M12 74v-8c0 5 12 9 26 9s26-4 26-9v8" fill="#E0A82E"/>
        <ellipse cx="38" cy="62" rx="26" ry="9" fill="{Y}"/><path d="M12 62v-8c0 5 12 9 26 9s26-4 26-9v8" fill="#E0A82E"/>
        <ellipse cx="38" cy="50" rx="26" ry="9" fill="{Y}"/>
        <circle cx="72" cy="34" r="18" fill="{W}"/><text x="72" y="42" text-anchor="middle" font-family="Sora,sans-serif" font-weight="800" font-size="22" fill="#B45309">&#8369;</text>""",
    "ledger": f"""
        <path d="M14 16h30c4 0 6 2 6 6v66c0-4-2-6-6-6H14z" fill="rgba(255,255,255,.16)" {_s().split('fill="none" ')[1]}/>
        <path d="M86 16H56c-4 0-6 2-6 6v66c0-4 2-6 6-6h30z" fill="rgba(255,255,255,.1)" {_s().split('fill="none" ')[1]}/>
        <path d="M22 30h20M22 42h20M22 54h14M60 30h18M60 42h18M60 54h12" {_s(3, W)}/>
        <path d="M60 66l6 6 12-14" {_s(4, Y)}/>""",
    "orgchart": f"""
        <rect x="34" y="8" width="32" height="20" rx="5" fill="{Y}"/>
        <rect x="6" y="64" width="26" height="20" rx="5" fill="{W}"/><rect x="37" y="64" width="26" height="20" rx="5" fill="{C}"/><rect x="68" y="64" width="26" height="20" rx="5" fill="{W}"/>
        <path d="M50 28v14M19 64V42h62v22M50 42v22" {_s(3)}/>""",
    "growth": f"""
        <path d="M10 82h80M10 82V14" {_s(3)}/>
        <path d="M18 70l20-18 16 10 28-34" {_s(5, Y)}/>
        <path d="M66 28h18v18" {_s(5, Y)}/>
        <rect x="20" y="74" width="60" height="0" fill="none"/>""",
    "hotel": f"""
        <rect x="14" y="14" width="46" height="74" rx="3" fill="rgba(255,255,255,.18)" {_s(2.8).split('fill="none" ')[1]}/>
        <path d="M24 28h8M42 28h8M24 42h8M42 42h8M24 56h8M42 56h8" {_s(4, Y)}/>
        <path d="M33 88V72h8v16" {_s(3)}/>
        <path d="M62 78h32" {_s(3)}/><path d="M68 78a16 16 0 0132 0" fill="{W}" {_s(2.4, W).split('fill="none" ')[1]}/>
        <circle cx="84" cy="58" r="3.5" fill="{W}"/><path d="M66 78h36" {_s(4)}/>""",
    "plane": f"""
        <path d="M92 14L8 44l30 12 10 28 12-18 22 10z" fill="rgba(255,255,255,.18)" {_s(3.4).split('fill="none" ')[1]}/>
        <path d="M38 56L92 14" {_s(3.4)}/><path d="M48 84l4-28" {_s(3, W)}/>
        <path d="M6 88c20 4 34-2 46-12" {_s(2.6, Y)} stroke-dasharray="4 6"/>""",
    "globe": f"""
        <circle cx="50" cy="50" r="38" fill="rgba(255,255,255,.12)" {_s(3.4).split('fill="none" ')[1]}/>
        <ellipse cx="50" cy="50" rx="16" ry="38" {_s(3, C)}/>
        <path d="M12 50h76M18 30h64M18 70h64" {_s(2.6, W)}/>
        <circle cx="68" cy="34" r="5" fill="{Y}"/>""",
    "store": f"""
        <path d="M10 36l8-22h64l8 22z" fill="{W}"/>
        <path d="M10 36c0 8 8 8 13.3 0 5.3 8 13.3 8 13.3 0 5.3 8 13.3 8 13.3 0 5.3 8 13.3 8 13.3 0C73 44 90 44 90 36" fill="{Y}"/>
        <rect x="16" y="48" width="68" height="40" rx="3" fill="rgba(255,255,255,.16)" {_s(2.8).split('fill="none" ')[1]}/>
        <rect x="26" y="58" width="22" height="18" rx="2" {_s(3, C)}/><rect x="58" y="58" width="16" height="30" rx="2" fill="{W}"/>""",
    "rocket": f"""
        <path d="M50 6c16 12 22 32 18 56H32C28 38 34 18 50 6z" fill="rgba(255,255,255,.2)" {_s(3.4).split('fill="none" ')[1]}/>
        <circle cx="50" cy="36" r="8" fill="{C}"/>
        <path d="M32 62L16 78l14-2 2-8M68 62l16 16-14-2-2-8" {_s(3.4, W)}/>
        <path d="M42 70c0 10 4 18 8 24 4-6 8-14 8-24" fill="{Y}"/>""",
    "bulb": f"""
        <path d="M50 8a26 26 0 0116 46c-4 4-6 8-6 14H40c0-6-2-10-6-14A26 26 0 0150 8z" fill="rgba(255,209,102,.35)" {_s(3.4, Y).split('fill="none" ')[1]}/>
        <path d="M40 78h20M43 86h14" {_s(4)}/>
        <path d="M44 38l6 8 6-8M50 46v14" {_s(3, W)}/>""",
    "heart_ecg": f"""
        <path d="M50 88C20 66 8 48 8 32c0-12 9-20 20-20 9 0 17 5 22 13 5-8 13-13 22-13 11 0 20 8 20 20 0 16-12 34-42 56z" fill="{P}" opacity=".92"/>
        <path d="M6 50h22l8-16 12 32 8-16h38" {_s(4, W)}/>""",
    "cross": f"""
        <rect x="14" y="14" width="72" height="72" rx="14" fill="rgba(255,255,255,.14)" {_s(3.4).split('fill="none" ')[1]}/>
        <path d="M50 30v40M30 50h40" {_s(10, W)}/>""",
    "stethoscope": f"""
        <path d="M28 10v26a16 16 0 0032 0V10" {_s(4)}/>
        <path d="M44 52v10a18 18 0 0036 0V54" {_s(4, C)}/>
        <circle cx="80" cy="48" r="8" fill="{Y}" stroke="{W}" stroke-width="3"/>
        <circle cx="28" cy="10" r="3.4" fill="{W}"/><circle cx="60" cy="10" r="3.4" fill="{W}"/>""",
    "microscope": f"""
        <path d="M42 8l14 8-14 34-14-8z" fill="rgba(255,255,255,.2)" {_s(3.2).split('fill="none" ')[1]}/>
        <path d="M36 52l8-2M62 24c16 8 22 26 12 42-6 8-16 12-28 12" {_s(4)}/>
        <path d="M16 90h68M26 78h40" {_s(5, W)}/>
        <circle cx="64" cy="60" r="3.5" fill="{Y}"/><path d="M22 66h8" {_s(3, C)}/>""",
    "flask": f"""
        <path d="M38 8h24M42 8v28L16 78c-4 8 0 14 8 14h52c8 0 12-6 8-14L58 36V8" fill="rgba(255,255,255,.14)" {_s(3.4).split('fill="none" ')[1]}/>
        <path d="M24 70h52l6 10c3 6 0 10-6 10H24c-6 0-9-4-6-10z" fill="{C}" opacity=".85"/>
        <circle cx="46" cy="60" r="3" fill="{W}"/><circle cx="58" cy="50" r="2.4" fill="{W}"/>""",
    "pills": f"""
        <g transform="rotate(-38 38 42)"><rect x="10" y="28" width="56" height="28" rx="14" fill="{W}"/><path d="M38 28h28a14 14 0 010 28H38z" fill="{P}"/></g>
        <circle cx="74" cy="72" r="16" fill="{Y}"/><path d="M62 72h24" {_s(3, "#B45309")}/>
        <path d="M22 80h8M26 76v8" {_s(4, C)}/>""",
    "brain": f"""
        <path d="M36 88V72C20 66 12 54 12 40 12 20 28 8 46 10c4-2 10-2 14 0 18-2 30 12 28 30-1 12-8 20-18 24v24z" fill="rgba(255,255,255,.14)" {_s(3.4).split('fill="none" ')[1]}/>
        <path d="M34 34c8-8 18-2 18 6M50 40c0 8 10 12 18 6M30 54c8 4 16 0 18-8M52 58c6 6 16 2 18-6" {_s(3, C)}/>
        <circle cx="72" cy="26" r="4" fill="{Y}"/>""",
    "chalkboard": f"""
        <rect x="8" y="12" width="84" height="56" rx="5" fill="rgba(255,255,255,.12)" {_s(4).split('fill="none" ')[1]}/>
        <path d="M20 30h26M20 42h18" {_s(3.4, W)}/>
        <text x="66" y="48" text-anchor="middle" font-family="Sora,sans-serif" font-weight="800" font-size="24" fill="{Y}">A+</text>
        <path d="M12 76h76M20 76v14M80 76v14" {_s(4)}/>""",
    "book": f"""
        <path d="M10 18c14-6 28-6 40 2v66c-12-8-26-8-40-2z" fill="rgba(255,255,255,.18)" {_s(3.2).split('fill="none" ')[1]}/>
        <path d="M90 18c-14-6-28-6-40 2v66c12-8 26-8 40-2z" fill="rgba(255,255,255,.1)" {_s(3.2).split('fill="none" ')[1]}/>
        <path d="M18 34c8-2 16-2 24 2M18 46c8-2 16-2 24 2M58 36c8-4 16-4 24-2" {_s(2.6, C)}/>""",
    "badge": f"""
        <path d="M50 6l34 12v26c0 22-15 38-34 46C31 82 16 66 16 44V18z" fill="rgba(255,255,255,.14)" {_s(3.4).split('fill="none" ')[1]}/>
        <path d="M50 28l6 12 13 2-10 9 3 13-12-7-12 7 3-13-10-9 13-2z" fill="{Y}"/>""",
    "fingerprint": f"""
        <path d="M24 44c0-18 12-30 26-30s26 12 26 30M34 78c-4-10-4-22-2-32 2-8 8-14 18-14s16 6 18 14c2 8 2 16 0 24M42 84c-2-10-2-24 0-34M50 86c0-12 0-26 0-36M58 80c2-10 2-20 0-30" {_s(3.4, W)}/>""",
    "magnifier": f"""
        <circle cx="42" cy="42" r="26" fill="rgba(255,255,255,.12)" {_s(5).split('fill="none" ')[1]}/>
        <path d="M62 62l28 28" {_s(8, Y)}/>
        <path d="M30 36c4-6 10-8 16-6" {_s(3, C)}/>""",
    "people": f"""
        <circle cx="50" cy="26" r="13" fill="{W}"/><path d="M26 70c0-14 10-24 24-24s24 10 24 24z" fill="{W}"/>
        <circle cx="20" cy="38" r="9" fill="{C}"/><path d="M4 74c0-10 7-18 16-18s16 8 16 18z" fill="{C}"/>
        <circle cx="80" cy="38" r="9" fill="{Y}"/><path d="M64 74c0-10 7-18 16-18s16 8 16 18z" fill="{Y}"/>
        <path d="M50 86c-14-8-18-14-18-20" {_s(0)}/>""",
    "hands_heart": f"""
        <path d="M50 54C34 44 28 36 28 28c0-6 5-10 10-10 5 0 9 3 12 7 3-4 7-7 12-7 5 0 10 4 10 10 0 8-6 16-22 26z" fill="{P}"/>
        <path d="M6 66l22-8c6-2 12 0 18 4l14 4c4 2 4 8-2 8H40M94 66L72 58c-6-2-12 0-18 4" {_s(4, W)}/>
        <path d="M6 66v20h22l24 6 34-12 8-14" {_s(4, W)}/>""",
    "capitol": f"""
        <path d="M50 8L10 30h80z" fill="{W}"/>
        <path d="M20 40v38M38 40v38M62 40v38M80 40v38" {_s(7, "rgba(255,255,255,.85)")}/>
        <path d="M8 82h84M4 92h92" {_s(5)}/>
        <circle cx="50" cy="22" r="4" fill="{Y}"/>""",
    "scales": f"""
        <path d="M50 10v74M30 88h40M22 24h56" {_s(4)}/>
        <path d="M22 24L8 56h28zM78 24L64 56h28z" {_s(3, Y)}/>
        <path d="M8 56a14 8 0 0028 0M64 56a14 8 0 0028 0" fill="{Y}"/>""",
    "crates": f"""
        <rect x="8" y="52" width="34" height="34" rx="3" fill="rgba(255,255,255,.2)" {_s(3).split('fill="none" ')[1]}/>
        <rect x="46" y="52" width="34" height="34" rx="3" fill="rgba(255,209,102,.3)" {_s(3, Y).split('fill="none" ')[1]}/>
        <rect x="27" y="18" width="34" height="34" rx="3" fill="rgba(94,225,240,.28)" {_s(3, C).split('fill="none" ')[1]}/>
        <path d="M8 69h34M46 69h34M27 35h34M25 52V18M60 52V18" {_s(2.4)}/>
        <path d="M80 28h14v54M80 28L94 14" {_s(3.4, W)}/>""",
    "passport": f"""
        <rect x="20" y="10" width="60" height="80" rx="7" fill="rgba(255,255,255,.18)" {_s(3.4).split('fill="none" ')[1]}/>
        <circle cx="50" cy="42" r="16" {_s(3, Y)}/><ellipse cx="50" cy="42" rx="6" ry="16" {_s(2.6, W)}/><path d="M34 42h32" {_s(2.6, W)}/>
        <path d="M32 72h36M38 80h24" {_s(3.4, W)}/>""",
    "sparkle": f"""
        <path d="M50 6l8 30 30 8-30 8-8 30-8-30-30-8 30-8z" fill="{W}" opacity=".95"/>
        <path d="M82 6l3 10 10 3-10 3-3 10-3-10-10-3 10-3z" fill="{Y}"/>""",
    "pen_tool": f"""
        <path d="M14 82C28 48 52 52 60 28" {_s(3, C)}/>
        <path d="M58 6l22 22-14 24-30 10 10-30z" fill="rgba(255,255,255,.2)" {_s(3.4).split('fill="none" ')[1]}/>
        <circle cx="46" cy="50" r="4" fill="{Y}"/>
        <rect x="8" y="76" width="12" height="12" rx="2" fill="{W}"/><rect x="62" y="22" width="10" height="10" rx="2" fill="{W}" transform="rotate(45 67 27)"/>""",
}


# ---------------------------------------------------------------------------
# COURSE -> (main glyph, accent glyph 1, accent glyph 2)
# ---------------------------------------------------------------------------
COURSE_SCENES = {
    "bsit":      ("laptop",     "network",     "binary"),
    "bscs":      ("code",       "network",     "binary"),
    "bsds":      ("chart",      "scatter",     "database"),
    "bscyber":   ("shield",     "binary",      "fingerprint"),
    "bsis":      ("dashboard",  "database",    "orgchart"),
    "bsemc":     ("gamepad",    "play",        "sparkle"),
    "bsce":      ("bridge",     "skyline",     "gears"),
    "bsme":      ("gears",      "bolt",        "blueprint"),
    "bsee":      ("bolt",       "circuit",     "gears"),
    "bsarch":    ("blueprint",  "skyline",     "pen_tool"),
    "bsid":      ("sofa",       "bulb",        "palette"),
    "bfaind":    ("chair",      "pen_tool",    "gears"),
    "bsmma":     ("camera",     "palette",     "pen_tool"),
    "bacomm":    ("mic",        "bubbles",     "camera"),
    "bsa":       ("calculator", "ledger",      "coins"),
    "bsba":      ("orgchart",   "growth",      "coins"),
    "bsma":      ("growth",     "calculator",  "ledger"),
    "bsca":      ("crates",     "passport",    "ledger"),
    "bshm":      ("hotel",      "globe",       "sparkle"),
    "bstm":      ("plane",      "globe",       "passport"),
    "bsentrep":  ("store",      "rocket",      "bulb"),
    "bsn":       ("heart_ecg",  "stethoscope", "cross"),
    "bsmedtech": ("microscope", "flask",       "cross"),
    "bspharma":  ("pills",      "flask",       "cross"),
    "bspsy":     ("brain",      "bubbles",     "hands_heart"),
    "bsed":      ("chalkboard", "book",        "bulb"),
    "bscrim":    ("badge",      "fingerprint", "magnifier"),
    "bssw":      ("hands_heart","people",      "cross"),
    "bais":      ("globe",      "passport",    "people"),
    "bapolsci":  ("capitol",    "scales",      "people"),
}

_FALLBACK = ("sparkle", "network", "book")


def _g(name: str, x: float, y: float, scale: float, opacity: float = 1.0, rot: float = 0.0) -> str:
    glyph = GLYPHS.get(name, GLYPHS["sparkle"])
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({scale}) translate(-50 -50)" '
        f'opacity="{opacity}">{glyph}</g>'
    )


def course_scene_svg(frame_id: str, c1: str, c2: str, label: str = "", uid: str = "x",
                     css_class: str = "course-banner", style: str = "", show_label: bool = True,
                     square: bool = False) -> str:
    """Return an inline <svg> illustration for a course. viewBox is 400x160 and scales with `slice`."""
    main, a1, a2 = COURSE_SCENES.get(frame_id, _FALLBACK)
    d1 = _mix(c1, "#0B1020", 0.55)
    d2 = _mix(c2, "#0B1020", 0.45)
    gid = f"cs_{frame_id}_{uid}"
    lab = ""
    if show_label and label:
        lab = (
            f'<g transform="translate(16 134)"><rect width="{14 + 9 * len(label)}" height="22" rx="11" '
            f'fill="rgba(8,11,18,.72)" stroke="rgba(255,255,255,.35)"/>'
            f'<text x="{(14 + 9 * len(label)) / 2}" y="15" text-anchor="middle" '
            f'font-family="JetBrains Mono,monospace" font-weight="700" font-size="11" letter-spacing="1.2" '
            f'fill="#FFFFFF">{label.upper()}</text></g>'
        )
    vb = "190 2 160 160" if square else "0 0 400 160"
    return (
        f'<svg class="{css_class}" style="{style}" viewBox="{vb}" preserveAspectRatio="xMidYMid slice" '
        f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label} illustration">'
        f'<defs>'
        f'<linearGradient id="{gid}_bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{d1}"/><stop offset="1" stop-color="{d2}"/></linearGradient>'
        f'<radialGradient id="{gid}_glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{c2}" stop-opacity=".75"/><stop offset="1" stop-color="{c2}" stop-opacity="0"/></radialGradient>'
        f'<pattern id="{gid}_dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="rgba(255,255,255,.16)"/></pattern>'
        f'</defs>'
        f'<rect width="400" height="160" fill="url(#{gid}_bg)"/>'
        f'<rect width="400" height="160" fill="url(#{gid}_dots)"/>'
        f'<circle cx="270" cy="82" r="105" fill="url(#{gid}_glow)"/>'
        f'<circle cx="270" cy="82" r="74" fill="none" stroke="rgba(255,255,255,.14)" stroke-dasharray="3 7"/>'
        f'{_g(a1, 74, 56, 0.62, 0.55, -8)}'
        f'{_g(a2, 142, 108, 0.46, 0.5, 8)}'
        f'{_g(main, 270, 82, 1.2, 1.0)}'
        f'{lab}'
        f'</svg>'
    )
