import random
import statistics as st

WEEKS_PER_YEAR = 52
TAX_RATE = 0.35


# ═════════════════════════════════════════════════════════════════
# FINANCIAL MEASURES  - in $ millions dollars
# ═════════════════════════════════════════════════════════════════
AMAZON = {
    2009: dict(sales=24_509, cost_of_goods_sold=18_978, interest=34, net_income=902,
               accounts_receivable=1_260, inventory=2_171, ppe=1_290, assets=13_813,
               accounts_payable=7_364, equity=5_257),
    2010: dict(sales=34_204, cost_of_goods_sold=26_561, interest=39, net_income=1_152,
               accounts_receivable=1_783, inventory=3_202, ppe=2_414, assets=18_797,
               accounts_payable=10_372, equity=6_864),
}

def gai(d):           return d["net_income"] + d["interest"] * (1 - TAX_RATE)  # earnings before interest
def roe(d):           return d["net_income"] / d["equity"]
def roa(d):           return gai(d) / d["assets"]
def rofl(d):          return roe(d) - roa(d)                                   # financial leverage
def margin(d):        return gai(d) / d["sales"]
def asset_turnover(d): return d["sales"] / d["assets"]
def apt(d):           return d["cost_of_goods_sold"] / d["accounts_payable"]   # accounts payable turnover
def art(d):           return d["sales"] / d["accounts_receivable"]             # accounts receivable turnover
def invt(d):          return d["cost_of_goods_sold"] / d["inventory"]          # inventory turnover
def ppet(d):          return d["sales"] / d["ppe"]                             # property, plant and equipment turnover
def c2c(d):           return WEEKS_PER_YEAR / invt(d) + WEEKS_PER_YEAR / art(d) - WEEKS_PER_YEAR / apt(d)  # cash-to-cash cycle (weeks)

def financial_demo():
    print("\n=== 0. FINANCIAL: Amazon (compare with the book) ===")
    for year, d in AMAZON.items():
        assert abs(roa(d) - margin(d) * asset_turnover(d)) < 1e-12   # ROA = margin x asset turnover
        print(f"{year}: ROE={roe(d):.1%}  ROA={roa(d):.1%}  ROFL={rofl(d):.1%}  "
              f"APT={apt(d):.2f}  ART={art(d):.2f}  INVT={invt(d):.2f}  "
              f"PPET={ppet(d):.2f}  C2C={c2c(d):.2f} wks")

print(financial_demo())


#1. Facilities
#-----------------------------------------------------------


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







     
