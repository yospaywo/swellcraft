I={
"scissors":'<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M8.6 7.6 20 18M8.6 16.4 20 6"/>',
"drop":'<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
"flame":'<path d="M12 3c1 4 5 5.5 5 10a5 5 0 0 1-10 0c0-2.5 1.5-3.5 2-5 1 1.5 2 2 3 2 0-3-1-5 0-7z"/>',
"sun":'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
"camera":'<rect x="3" y="7" width="18" height="13" rx="2"/><circle cx="12" cy="13.5" r="3.5"/><path d="M8 7l1.5-3h5L16 7"/>',
"shower":'<path d="M4 20V8a4 4 0 0 1 4-4h2a4 4 0 0 1 4 4"/><path d="M10 12h8M12 15v1M15 15v1M18 15v1M13 18v1M16 18v1"/>',
"pipe":'<path d="M3 9h7a4 4 0 0 1 4 4v8M3 13h7M18 21v-8a8 8 0 0 0-8-8H3"/>',
"wrench":'<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>',
"tap":'<path d="M4 10h10a4 4 0 0 1 4 4v1M8 10V6h4v4M18 18v2"/>',
"car":'<path d="M5 16V11l2-5h10l2 5v5M3 16h18v3H3zM7 19v1M17 19v1"/><circle cx="7.5" cy="13" r="1"/><circle cx="16.5" cy="13" r="1"/>',
"gauge":'<path d="M4 16a8 8 0 1 1 16 0"/><path d="M12 16l4-5"/><circle cx="12" cy="16" r="1.2"/>',
"spring":'<path d="M8 3h8M8 21h8M8 6l8 2-8 2 8 2-8 2 8 2-8 2"/>',
"sparkle":'<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 3v3M17.5 4.5h3"/>',
"palette":'<path d="M12 3a9 9 0 1 0 0 18c1.5 0 2-1 2-2s-1-1.5-1-2.5S14 15 15 15h2a4 4 0 0 0 4-4c0-4.4-4-8-9-8z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7.5" r="1"/><circle cx="14.5" cy="7.5" r="1"/>',
"wave":'<path d="M5 4c4 3-4 6 0 9s-4 6 0 9M11 4c4 3-4 6 0 9s-4 6 0 9M17 4c4 3-4 6 0 9s-4 6 0 9"/>',
"child":'<circle cx="12" cy="5" r="2.5"/><path d="M12 8v7M8 11h8M10 21l2-6 2 6"/>',
"cap":'<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
"chat":'<path d="M4 18l1.3-3.5A7.5 7.5 0 1 1 8 18.5z"/>',
"calendar":'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M9 15l2 2 4-4"/>',
"check":'<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>',
"key":'<circle cx="8" cy="14" r="4"/><path d="M11 11l9-9M16 6l3 3"/>',
"kitchen":'<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M4 10h16M8 6v1M8 14v3"/>',
}
RULES=[("blocked","pipe"),("car key","key"),("lock","key"),("tow","car"),("vehicle","car"),("recovery","car"),("fridge","kitchen"),("toilet","tap"),("bathroom","shower"),("audi","car"),("bmw","car"),("paint","palette"),("overhaul","gauge"),("diagnos","gauge"),("fault","gauge"),("clutch","gauge"),("washing","drop"),("air condition","wave"),("leak","drop"),("shower","shower"),("cctv","camera"),("camera","camera"),("inspection","camera"),("solar","sun"),("geyser","flame"),("blocked","pipe"),("drain","pipe"),("kitchen","kitchen"),("tuning","gauge"),("performance","gauge"),("suspension","spring"),("servic","wrench"),("repair","wrench"),
("botox","sparkle"),("straight","wave"),("keratin","wave"),("treatment","sparkle"),("perm","wave"),("braid","wave"),("colour","palette"),("color","palette"),("highlight","palette"),("extension","sparkle"),("kids","child"),("children","child"),("training","cap"),("men","scissors"),("cut","scissors"),("blow","scissors"),("styling","scissors")]
def pick(title):
    t=title.lower()
    for k,v in RULES:
        if k in t: return v
    return "check"
def svg(name,size=26):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I[name]}</svg>'
STEP_ICONS=["chat","calendar","check"]
