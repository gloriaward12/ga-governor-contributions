#!/usr/bin/env python3
"""Build the weekly Governor Pulse + Chapter HTML email from a JSON spec.
Usage: build_email.py spec.json out.html
Email-safe: tables, inline styles, system fonts, 640px max, images referenced as cid:att0 (banner.png: Governor Pulse + Chapter marks, Weekly Brief tag), https://governor-pulse.vercel.app/brief/pulse.png (pulse), https://governor-pulse.vercel.app/brief/chapter.png (chapter)."""
import json, sys, html

INK, MUTE, LINE, CANVAS = "#1F2A37", "#6B7280", "#E3E6EE", "#F4F6FA"
NAVY, GOLD, BLUE, PURPLE, GREEN = "#1F2A44", "#C9A24A", "#1A5FD1", "#5B52E6", "#1E8E5A"
FONT = "font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,Arial,sans-serif;"

def esc(s): return html.escape(str(s))

def kpi_row(tiles):
    cells = []
    for t in tiles:
        delta = ""
        if t.get("delta"):
            color = GREEN if not str(t["delta"]).startswith("-") else "#B42318"
            delta = f'<div style="{FONT}font-size:12px;color:{color};margin-top:3px;font-weight:600">{esc(t["delta"])}</div>'
        cells.append(f'''<td width="{int(100/len(tiles))}%" valign="top" style="padding:0 6px">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#FFFFFF;border:1px solid {LINE};border-radius:10px">
   <tr><td style="padding:14px 14px 12px">
    <div style="{FONT}font-size:11px;letter-spacing:.6px;text-transform:uppercase;color:{MUTE};font-weight:600">{esc(t["label"])}</div>
    <div style="{FONT}font-size:24px;line-height:30px;color:{INK};font-weight:700;margin-top:4px">{esc(t["value"])}</div>
    {delta}
    <div style="{FONT}font-size:12px;color:{MUTE};margin-top:3px">{esc(t.get("sub",""))}</div>
   </td></tr></table></td>''')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:14px -6px 0;width:calc(100% + 12px)"><tr>{"".join(cells)}</tr></table>'

def bar_table(rows, accent):
    mx = max(r["amt"] for r in rows) or 1
    out = []
    for r in rows:
        w = max(3, int(100 * r["amt"] / mx))
        out.append(f'''<tr>
 <td style="{FONT}font-size:13px;color:{INK};padding:5px 0;white-space:nowrap">{esc(r["name"])}</td>
 <td width="46%" style="padding:5px 10px"><table role="presentation" cellpadding="0" cellspacing="0" width="100%"><tr><td style="background:{CANVAS};border-radius:4px"><div style="width:{w}%;height:10px;background:{accent};border-radius:4px"></div></td></tr></table></td>
 <td align="right" style="{FONT}font-size:13px;color:{INK};padding:5px 0;white-space:nowrap;font-weight:600">${r["amt"]:,.0f}</td>
 <td align="right" style="{FONT}font-size:12px;color:{MUTE};padding:5px 0 5px 10px;white-space:nowrap">{r["n"]} gift{"s" if r["n"]!=1 else ""}</td>
</tr>''')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:10px">{"".join(out)}</table>'

def section(icon_url, title, asof, accent, body, link=None, link_label="Open"):
    return f'''<tr><td style="padding:26px 28px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
  <td width="36"><img src="{icon_url}" width="32" height="32" alt="" style="display:block;border-radius:16px"></td>
  <td style="{FONT}padding-left:10px"><div style="font-size:17px;font-weight:700;color:{INK}">{esc(title)}</div><div style="font-size:12px;color:{MUTE}">{esc(asof)}</div></td>
  {f'<td align="right" valign="middle"><a href="{link}" style="{FONT}display:inline-block;background:{accent};color:#FFFFFF;text-decoration:none;font-size:12px;font-weight:700;padding:8px 14px;border-radius:16px;white-space:nowrap">{esc(link_label)} &rarr;</a></td>' if link else ''}
 </tr></table>
 <div style="height:3px;background:{accent};border-radius:2px;margin:12px 0 2px;width:48px"></div>
 {body}
</td></tr>'''

def para(text, strong=False):
    return f'<p style="{FONT}font-size:14px;line-height:21px;color:{INK};margin:12px 0 0;{"font-weight:600" if strong else ""}">{text}</p>'

def bullets(items):
    lis = "".join(f'<li style="margin:4px 0">{i}</li>' for i in items)
    return f'<ul style="{FONT}font-size:14px;line-height:21px;color:{INK};margin:10px 0 0;padding-left:20px">{lis}</ul>'

def calendar(items):
    rows = "".join(f'''<tr><td width="92" valign="top" style="{FONT}font-size:12px;font-weight:700;color:{PURPLE};padding:6px 0;border-top:1px solid {LINE}">{esc(d)}</td><td valign="top" style="{FONT}font-size:13px;line-height:19px;color:{INK};padding:6px 0;border-top:1px solid {LINE}">{esc(w)}</td></tr>''' for d, w in items)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:10px">{rows}</table>'

def note(text, color=GOLD):
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:14px"><tr><td style="border-left:3px solid {color};background:{CANVAS};padding:9px 12px;{FONT}font-size:13px;line-height:19px;color:{INK}">{text}</td></tr></table>'

def build(spec):
    gp, ch = spec["pulse"], spec["chapter"]
    gp_body = kpi_row(gp["kpis"])
    gp_body += para(f'<b>Inaugural family.</b> {esc(gp["inaug_line"])}')
    gp_body += bar_table(gp["top_codes"], BLUE)
    if gp.get("tickets_line"): gp_body += para(esc(gp["tickets_line"]))
    if gp.get("campaign_line"): gp_body += para(f'<b>Campaign.</b> {esc(gp["campaign_line"])}')
    for n in gp.get("notes", []): gp_body += note(esc(n))
    ch_body = kpi_row(ch["kpis"])
    ch_body += para(f'<b>Legislature.</b> {esc(ch["legislature_line"])}')
    ch_body += para("<b>Ahead</b>", strong=True) + calendar(ch["calendar"])
    ch_body += para(f'<b>Product.</b> {esc(ch["product_line"])}')
    if ch.get("open_line"): ch_body += note(esc(ch["open_line"]), PURPLE)
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{esc(spec["subject"])}</title></head>
<body style="margin:0;padding:0;background:#EEF0F5">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#EEF0F5"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%;background:#FFFFFF;border-radius:14px;overflow:hidden;border:1px solid {LINE}">
 <tr><td><img src="cid:att0" width="640" alt="Governor Pulse · Chapter — Weekly Brief" style="display:block;width:100%;height:auto"></td></tr>
 <tr><td style="padding:22px 28px 0;{FONT}">
  <div style="font-size:13px;color:{MUTE}">{esc(spec["dateline"])}</div>
  <div style="font-size:22px;font-weight:700;color:{INK};margin-top:4px">{esc(spec["headline"])}</div>
  <p style="font-size:14px;line-height:21px;color:{INK};margin:10px 0 0">{esc(spec["opener"])}</p>
 </td></tr>
 {section("cid:att1", "Governor Pulse", gp["asof"], BLUE, gp_body, gp.get("link"), "Open Governor Pulse")}
 {section("cid:att2", "Chapter", ch["asof"], PURPLE, ch_body, ch.get("link"), "Open Chapter")}
 <tr><td style="padding:26px 28px 24px;{FONT}">
  <p style="font-size:14px;line-height:21px;color:{INK};margin:0">{esc(spec["signoff"])}</p>
  <div style="border-top:1px solid {LINE};margin-top:20px;padding-top:12px;font-size:11px;line-height:16px;color:{MUTE}">Governor Pulse: <a href="{esc(gp.get("link",""))}" style="color:{MUTE}">{esc(gp.get("link",""))}</a> &nbsp;·&nbsp; Chapter: <a href="{esc(ch.get("link",""))}" style="color:{MUTE}">{esc(ch.get("link",""))}</a><br>Governor Pulse figures come from NGP exports as of the dates shown; Chapter figures from the nightly build. For the recipients only; no donor contact details are included.</div>
 </td></tr>
</table></td></tr></table></body></html>'''

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    open(sys.argv[2], "w").write(build(spec))
    print("wrote", sys.argv[2])
