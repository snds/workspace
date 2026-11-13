# Frame manifest: (app, group, index, name, x, y, w, h) for graphite; stone = same + dy.
M = {
 "vale": dict(dy=4300, mob=["Mail — Inbox","Mail — Message","Mail — Compose","Mail — Search","Mail — Folders sheet","Mail — Inbox zero","Mail — Sync error","Calendar — Day","Calendar — Event","Calendar — New event","Contacts — List","Contacts — Person","Contacts — Edit","Notes — List","Notes — Note","Settings"],
   desk=["Mail — Inbox + message","Mail — Compose","Mail — Search","Mail — Inbox zero","Mail — Sync error","Calendar — Week","Calendar — Event","Calendar — New event","Contacts — List + person","Contacts — Edit","Notes — List + note","Settings"], sy=2800),
 "warpcore": dict(dy=6800, mob=["Chat — Conversation","Chat — New","Chat — Agent sheet","Docs — List","Docs — Reader","Tasks — List","Tasks — Detail","Tasks — Review diff","Tasks — New task","Tasks — Running","Tasks — Failed","Tasks — Nothing waiting","Search","Spend","Settings"],
   desk=["Tasks — Needs you","Tasks — Review diff","Tasks — Running","Tasks — Failed","Tasks — New task","Tasks — Nothing waiting","Chat — Conversation","Chat — New","Docs — List + reader","Search","Spend","Settings"], sy=5300,
   cwd=["Context panel — Tasks","Context panel — Artifacts","Context panel — Environments","Rail — task finished","Focus — chat only","Artifact open","Environment picker"],
   cwm=["Chat — context strip","Context sheet","Artifact — full screen","Environment sheet"]),
 "lockdown": dict(dy=4300, mob=["Items — List","Item — Login","Item — Passkey","Item — Card","Item — Secure note","New item — Type sheet","New item — Login","Codes","Health","Health — Weak password","Sign-in request — Review","Vaults — Switch sheet","Locked","Search — No results","Search — Results","Settings"],
   desk=["Items — Login + sign-in","Item — Passkey","Item — Card","Item — Secure note","New item — Login","Codes","Health","Health — Weak password","Sign-in request — Review","Locked","Search — No results","Settings"], sy=2800),
 "synapse": dict(dy=4300, mob=["Overview","Harness change — Review","Checks — Failing","Check — Detail","Skills — List","Skill — Detail","Skill — New","Knowledge — List","Knowledge — Note","Harnesses — List","Harness — Detail","Personas","Agents — Disconnected","Workspaces — Switch sheet","Workspace — Empty","Settings"],
   desk=["Overview","Harness change — Review","Checks — Failing + detail","Skills — List + detail","Skill — New","Knowledge — List + note","Harnesses — List + detail","Personas","Agents — Disconnected","Workspace — Empty","Search","Settings"], sy=2800),
}
STATES = ["Swipe actions","Scrolled — dock minimized","Quick create","Loading"]
def frames():
    out = []
    for app, c in M.items():
        base = []
        for i, n in enumerate(c["mob"]): base.append(("Mobile", f"{i+1:02d} {n}", 100+450*i, 400, 390, 844))
        for i, n in enumerate(c["desk"]): base.append(("Desktop", f"{i+1:02d} {n}", 100+1540*i, 1500, 1440, 1024))
        for i, n in enumerate(c.get("cwd", [])): base.append(("Chat workspace", f"{i+1:02d} {n}", 100+1540*i, 2900, 1440, 1024))
        for i, n in enumerate(c.get("cwm", [])): base.append(("Chat workspace", f"Mobile {i+1:02d} {n}", 100+450*i, 4100, 390, 844))
        for i, n in enumerate(STATES): base.append(("States", f"{i+1:02d} {n}", 100+450*i, c["sy"], 390, 844))
        for theme, dy in (("graphite", 0), ("stone", c["dy"])):
            for g, n, x, y, w, h in base: out.append(dict(app=app, theme=theme, group=g, name=n, x=x, y=y+dy, w=w, h=h))
    return out
if __name__ == "__main__":
    f = frames(); print(len(f))
