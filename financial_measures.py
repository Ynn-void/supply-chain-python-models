from mimetypes import init
import random
import statistics as st

weeks = 52

Tax_rate = 0.35

# ═════════════════════════════════════════════════════════════
#0 Finances measures (real dates on Amazon in $million;s CAP1#
# ═════════════════════════════════════════════════════════════

Amazon = {

    2009: dict(ventas= 24_509 , costo_ventas = 18_978, interes = 34, utilidad_neta = 902,
            cxc =1_260, inventario = 2_171, ppe = 1_290, activos = 13_813,
            cxp = 7_364, capital = 5_257),

    2010: dict(ventas=34_204, costo_ventas=26_561, interes=39, utilidad_neta=1_152,
               cxc=1_783, inventario=3_202, ppe=2_414, activos=18_797,
               cxp=10_372, capital=6_864),        
}


def gai(d):    return d["utilidad_neta"] + d["interes"] * (1 - Tax_rate)
def roe(d):    return d["utilidad_neta"] / d["capital"]
def roa(d):    return gai(d) / d["activos"]
def rofl(d):   return roe(d) - roa(d)
def margen(d):  return gai(d) / d["ventas"] 
def rot_activos(d): return d["ventas"] / d["activos"]
def apt(d): return d["costo_ventas"] / d["cxp"]
def art(d): return d["ventas"] / d["cxc"]
def invt(d): return d["costo_ventas"] / d["inventario"]
def ppet(d): return d["ventas"] / d["ppe"]
def c2c(d): return weeks / invt(d) + weeks / art(d) - weeks / apt(d)



def financial_demo():
    print("\n=== 0. Financiero: AMAZON (Compara con el libro) ===")
    for anio, d in Amazon.items():
        assert abs(roa(d) - margen(d) * rot_activos(d)) < 1e-12
        print(f"{anio}: ROE={roe(d):.1%} ROA={roa(d):.1%} ROFL={rofl(d):.1%}"
              f"APT={apt(d):.2f} ART={art(d):.2f} INVT={invt(d):.2f}"
              f"PPET={ppet(d):.2f} C2C={c2c(d):.2} sem")


print(financial_demo())



# ═════════════════════════════════════════════════════════════
#1. Facilities
# ═════════════════════════════════════════════════════════════

def utilization(produced, capacity):    return produced/capacity
def flow_efficiency(theorical_time, actual_time): return theorical_time/actual_time
def unit_cost(total_cost, units):   return total_cost/units


def facilities_demo():
    print("\n=== 1. Faciliteis =====")
    plants = {
        "Dedicated (efficient)": dict(capacity=1000, produced=950, theorical_time=4, actual_time=5, cost=38_000),
        "Flexible (responsive)": dict(capacity=1000, produced=700, theorical_time=4, actual_time=9, cost=35_000),
    }

    for name, p in plants.items():
         print(f"{name}: utilization = {utilization(p['produced'], p['capacity']):.0%}"
               f"flow efficiency= {flow_efficiency (p['theorical_time'], p['actual_time']):.0%}"
               f"unit_cost = {unit_cost (p['cost'], p['produced']):.2f}"  )


print(facilities_demo())



# ═════════════════════════════════════════════════════════════════
# 2. INVENTORY  Little's Law + reorder policy simulation
# ════════════════════════════════════════════════════════════════
def little(throughput, flow_time):   # I = D x T
    return throughput * flow_time

def simulate_inventory(safety_stock, days=365, seed=7):
    """(s, S) policy: if inventory position <= s, order up to S."""
    rnd = random.Random(seed)
    mean_demand, std_dev, lead_time, lot_size = 100, 30, 10, 400
    s = mean_demand * lead_time + safety_stock   # reorder point
    S = s + lot_size                             # order-up-to level
    inventory, pending_orders = S, []            # pending_orders = [(arrival_day, quantity)]
    history, total_demand, sold, stockout_days = [], 0, 0, 0

    for day in range(days):
        inventory += sum(q for d, q in pending_orders if d == day)            # orders arrive
        pending_orders = [(d, q) for d, q in pending_orders if d != day]
        demand = max(0, round(rnd.gauss(mean_demand, std_dev)))
        sale = min(inventory, demand)
        inventory -= sale
        total_demand += demand
        sold += sale
        stockout_days += (inventory == 0)
        position = inventory + sum(q for _, q in pending_orders)              # on hand + on the way
        if position <= s:
            pending_orders.append((day + lead_time, S - position))
        history.append(inventory)

    avg_inventory = st.mean(history)
    turnover = sold / avg_inventory                                           # times per year (in units)
    return dict(avg_inventory=avg_inventory, turnover=turnover, days_of_inventory=days / turnover,
                fill_rate=sold / total_demand, stockout_fraction=stockout_days / days)

def inventory_demo():
    print("\n=== 2. INVENTORY ===")
    print(f"Little: 60 units/h x 10 h = {little(60, 10):.0f} units; with T=5 h -> {little(60, 5):.0f}")
    print("Effect of safety stock (responsiveness vs efficiency trade-off):")
    print(f"{'SS':>5} {'avg inv':>9} {'turnover':>9} {'days inv':>9} {'fill rate':>10} {'stockout':>9}")
    for ss in (0, 100, 250):
        r = simulate_inventory(ss)
        print(f"{ss:>5} {r['avg_inventory']:>9.0f} {r['turnover']:>9.1f} {r['days_of_inventory']:>9.1f} "
              f"{r['fill_rate']:>10.1%} {r['stockout_fraction']:>9.1%}")


if __name__ == "__main__":
    print(inventory_demo())

# ═════════════════════════════════════════════════════════════
#3 TRANSPORTATION
# ═════════════════════════════════════════════════════════════

SHIPMENTS = [ #this is mode, units, cost $

    ("air", 50, 900), ("air", 40, 760),
    ("truck", 800, 1_600), ("truck", 750, 1_500),
    ("ship", 5_000, 4_000),
]


def avg_cost_per_shipment(shipments):   return st.mean(c for _, _, c in shipments)
def avg_shipment_size(shipments):       return st.mean(u for _, u, _ in shipments)
def cost_per_unit(shipments):           return sum(c for *_, c in shipments) / sum(u for _, u, _ in shipments)
def fraction_by_mode(shipments):
    total = sum(u for _, u, _ in shipments)
    modes = {m for m, _, _ in shipments}
    return {m: sum(u for mm, u, _ in shipments if mm == m) / total for m in modes}

def transportation_demo():
    print("\n=== 3.TRANSPORTATION ===")
    print(f"Aveg cost/shipment=${avg_cost_per_shipment(SHIPMENTS):,.0f} "
          f"avg size= {avg_shipment_size(SHIPMENTS):,.0f} units "
          f"cost/units=${cost_per_unit(SHIPMENTS):.2f}")    
    for m in ("air", "truck", "ship"):
        subset = [s for s in SHIPMENTS if s[0] == m]
        print(f" {m:<6} ${cost_per_unit(subset):>6.2f}/unit "
              f"{fraction_by_mode(SHIPMENTS)[m]:.0%} of volume")
              

# ═════════════════════════════════════════════════════════════
#4 INFORMATION (for forecast error + bullwhip effect)
# ═════════════════════════════════════════════════════════════


def forecast_error(actual, forecast):
    return st.mean(abs(a - f) / a for a, f in zip(actual, forecast))

def variability_ratio(demand, orders):
    return st.pstdev(demand)/ st.pstdev(orders)

def information_demo(k=3, lead_time=2, n=60, seed=3):
    print("\n=== 4. INFORMATION ===")
    rnd = random.Random(seed)
    demand = [max(1, round(rnd.gauss(100, 20))) for _ in range(n)]
    forecast = [st.mean(demand[t - k:t]) for t in range(k, n)]
    error = forecast_error(demand[k:], forecast)     
    target = [f * (lead_time + 1) for f in forecast] 
    orders = [demand[k + i] + (target[i] - target[i - 1]) for i in range(1, len(forecast))]
    ratio = variability_ratio(demand[k + 1:], orders)
    print(f"Forecast error (moving average {k}): {error:.1%}")
    print(f"Demand/orders variability = {ratio:.2f} -->  "
          f"{'bullwhip effect (orders more volatile than demand)' if ratio < 1 else 'no bullwhip effect'}")


# ═════════════════════════════════════════════════════════════
#5. SOURCING
# ═════════════════════════════════════════════════════════════




def generate_deliveries(mean_lead_time, lead_time_sigma, price, n=40, seed = 1):
    rnd = random.Random(seed)
    deliveries = []
    for _ in range(n):
        actual = max(1, round(rnd.gauss(mean_lead_time, lead_time_sigma)))
        deliveries.append(dict(promised = mean_lead_time, actual = actual, price = price, quantity=rnd.randint(50, 150)))
    return deliveries


def on_time_fraction(deliveries):       return sum(x["actual"]  <= x["promised"] for x in deliveries) / len(deliveries)
def avg_lead_time(deliveries):          return st.mean(x["actual"] for x in deliveries)
def reliability(deliveries):            return st.pstdev(x["actual"] - x["promised"] for x in deliveries)
def weighted_avg_price(deliveries):     return sum(x["price"] * x["quantity"] for x in deliveries) / sum(x["quantity"] for x in deliveries)    

def sourcing_demo():
    print("\n === 5. SOURCING ====")
    suppliers = {"Asia (cheap, far)":       generate_deliveries(35, 8, 10.0),
                 "Local (pricey, near)":    generate_deliveries(5, 1, 14.0)}
    for name, d in suppliers.items():
        print(f"{name} price=${weighted_avg_price(d):.2f}  lead_time = {avg_lead_time(d):.1f} d "
              f"on time={on_time_fraction(d):.0%} deviation = {reliability(d):.1f} d")

# ═════════════════════════════════════════════════════════════
#6. PRICING      shipping menu; cost are assumptions
# ═════════════════════════════════════════════════════════════


def profit_margin(price, cost): return (price - cost) / price
def pricing_demo():
    print("\n === 6. PRICING: Shipping menu ($30 order) ===")

    menu = {"free 7-14 d": (0.00, 3.50), "standard 3-5 d": (4.98, 5.00), "1 day": (22.97, 18.00)}
    for name, (price, cost) in menu.items():
        print(f"{name:<15} charges ${price:>5.2f} cost ${cost:>5.2f} -> net shipping ${price - cost:+.2f}")
    prices = [p for p, _ in menu.values()]        
    print(f"Shipping price range: ${min(prices):.2f} - ${max(prices):.2f}")
    print("Idea: whoever values speed pays for the responsiveness; the rest keeps cost low")


if __name__ == "__main__":
    financial_demo()
    facilities_demo()
    inventory_demo()
    transportation_demo()
    information_demo()
    sourcing_demo()
    pricing_demo()
