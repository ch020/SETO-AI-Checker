from __future__ import annotations
import io, base64, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def _b64(plt_fig) -> str:
    buf = io.BytesIO()
    plt_fig.savefig(buf, format="png", bbox_inches="tight", dpi=180)
    plt.close(plt_fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

def gauge(percent: float, title: str = "AI-style") -> str:
    # doughnut gauge: percent 0..100
    p = max(0.0, min(100.0, percent or 0.0))
    fig, ax = plt.subplots(figsize=(3.2, 3.2))
    ax.pie([p, 100 - p], startangle=90, counterclock=False, wedgeprops=dict(width=0.35))
    ax.set(aspect="equal")
    ax.set_title(f"{title}\n{p:.1f}%", pad=14)
    return _b64(fig)

def bar(values: dict[str, float], title: str) -> str:
    keys = list(values.keys())
    vals = [values[k] for k in keys]
    fig, ax = plt.subplots(figsize=(3.6, 2.2))
    ax.bar(keys, vals)
    ax.set_title(title)
    ax.tick_params(axis='x', labelrotation=45)
    return _b64(fig)

def radar(values: dict[str, float], title: str) -> str:
    # simple radar with up to 6 metrics
    labels = list(values.keys())[:6]
    data = [float(values[k]) for k in labels]
    if not data:
        data = [0]
        labels = ["none"]
    angles = [n / float(len(labels)) * 2 * math.pi for n in range(len(labels))]
    data += data[:1]; angles += angles[:1]
    fig = plt.figure(figsize=(3.2, 3.2))
    ax = fig.add_subplot(111, polar=True)
    ax.plot(angles, data)
    ax.fill(angles, data, alpha=0.25)
    ax.set_thetagrids([a * 180 / math.pi for a in angles[:-1]], labels)
    ax.set_title(title)
    return _b64(fig)