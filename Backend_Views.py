from datetime import datetime, date
from rest_framework.decorators import api_view
from rest_framework.response import Response
import numpy as np


def age(dob):
    t = date.today()
    return t.year - dob.year - ((t.month, t.day) < (dob.month, dob.day))


def check(d):
    e = []

    a = age(d["dob"])
    if a < 23 or a > 56:
        e.append("Invalid age")

    if d["ppt"] < 5 or d["ppt"] > 10:
        e.append("Invalid PPT")

    if d["pt"] < 10 or d["pt"] > 20:
        e.append("Invalid PT")

    if d["pt"] <= d["ppt"]:
        e.append("PT should be greater than PPT")

    if d["premium"] < 10000 or d["premium"] > 50000:
        e.append("Invalid premium")

    m = max(10 * d["premium"], 5000000)
    if d["sum_assured"] < m:
        e.append("Sum assured too low")

    return e


@api_view(['POST'])
def illustration(request):
    try:
        b = request.data

        d = {
            "dob": datetime.strptime(b["dob"], "%Y-%m-%d").date(),
            "premium": float(b["premium"]),
            "sum_assured": float(b["sum_assured"]),
            "pt": int(b["pt"]),
            "ppt": int(b["ppt"])
        }
    except:
        return Response({"error": "bad input"}, status=400)

    err = check(d)
    if err:
        return Response({"errors": err}, status=400)

    rates = [2.5,3,3.5,3.5,3.5,3.5,3,3,3,3,3,2.5,3,3,2.5,5,4,4.5,4,25]

    out = []
    cf = []
    total_bonus = 0

    for y in range(1, d["pt"] + 1):
        p = d["premium"] if y <= d["ppt"] else 0
        r = rates[y - 1]
        bns = d["sum_assured"] * r / 100
        total_bonus += bns

        m = 0
        c = -p

        if y == d["pt"]:
            m = d["sum_assured"] + total_bonus
            c = m

        if p == 0 and y != d["pt"]:
            c = 0

        out.append({
            "year": y,
            "premium": p,
            "bonus": round(bns, 2),
            "maturity": round(m, 2),
            "cashflow": round(c, 2)
        })

        cf.append(c)

    irr = round(np.irr(cf) * 100, 2)

    return Response({
        "age": age(d["dob"]),
        "irr": irr,
        "data": out
    })