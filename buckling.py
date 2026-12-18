import math

K = {
    1: ("Pinned-Pinned", 1.0),
    2: ("Fixed-Free", 2.0),
    3: ("Fixed-Pinned", 0.7),
    4: ("Fixed-Fixed", 0.5),
}

Length_for_m = {"mm": 0.001, "cm": 0.01, "m": 1.0}
Stress_for_pa = {"gpa": 1e9, "mpa": 1e6, "pa": 1.0}
Stress_label = {"gpa": "GPa", "mpa": "MPa", "pa": "Pa"}


def second_moment_of_area(b, h):
    Iz = b * h**3 / 12
    Iy = h * b**3 / 12
    return Iz, Iy


def effective_length(k_factor, L):
    return k_factor * L


def critical_load(E, I, Le):
    return math.pi**2 * E * I / Le**2


def boundary_condition(choice):
    return K.get(choice)


def read_positive(prompt):
    while True:
        try:
            value = float(input(prompt))
            if value > 0 and math.isfinite(value):
                return value
            print("  Error: value must be a finite number greater than zero.")
        except ValueError:
            print("  Error: please enter a number.")


def read_unit(prompt, options):
    while True:
        unit = input(prompt).strip().lower()
        if unit in options:
            return unit
        print("  Error: choose one of:", ", ".join(options))


def read_choice():
    print("\nBoundary conditions:")
    for key, (name, k) in K.items():
        print(f"  {key}. {name} (K = {k})")
    while True:
        try:
            choice = int(input("Select boundary condition (1-4): "))
            if boundary_condition(choice) is not None:
                return choice
        except ValueError:
            pass
        print("  Error: enter a whole number from 1 to 4.")


def calculate(b_m, h_m, L_m, E_pa, k_factor):
    Iz, Iy = second_moment_of_area(b_m, h_m)
    I_min = min(Iz, Iy)
    Le = effective_length(k_factor, L_m)
    Pcr = critical_load(E_pa, I_min, Le)
    if Iy < Iz:
        axis = "Iy"
    elif Iz < Iy:
        axis = "Iz"
    else:
        axis = "Iz = Iy"
    return {
        "Iz": Iz,
        "Iy": Iy,
        "I_min": I_min,
        "axis": axis,
        "Le": Le,
        "Pcr": Pcr,
    }


def run_once():
    print("\n--- Enter column data ---")
    ulen = read_unit("Length unit for b, h, L (mm/cm/m): ", Length_for_m)
    b = read_positive(f"Width b ({ulen}): ") * Length_for_m[ulen]
    h = read_positive(f"Depth h ({ulen}): ") * Length_for_m[ulen]
    L = read_positive(f"Length L ({ulen}): ") * Length_for_m[ulen]

    ustr = read_unit("Unit for Young's modulus E (GPa/MPa/Pa): ", Stress_for_pa)
    E = read_positive(f"Young's modulus E ({Stress_label[ustr]}): ") * Stress_for_pa[ustr]

    name, k = K[read_choice()]
    r = calculate(b, h, L, E, k)

    print("\n========== RESULTS ==========")
    print(f"Boundary condition : {name} (K = {k})")
    print(f"Iz                 : {r['Iz']:.6e} m^4")
    print(f"Iy                 : {r['Iy']:.6e} m^4")
    note = "" if r["axis"] == "Iz = Iy" else ", smaller value"
    print(f"Governing I        : {r['I_min']:.6e} m^4 ({r['axis']}{note})")
    print(f"Effective length Le: {r['Le']:.4f} m")
    print(f"Critical load Pcr  : {r['Pcr']:.2f} N = {r['Pcr'] / 1000:.2f} kN")
    print("=============================")


def main():
    print("EULER COLUMN BUCKLING CALCULATOR")
    while True:
        print("\n1. Calculate buckling load")
        print("2. Exit")
        option = input("Choose an option: ").strip()
        if option == "1":
            run_once()
        elif option == "2":
            print("Program ended.")
            break
        else:
            print("  Error: enter 1 or 2.")


if __name__ == "__main__":
    main()
