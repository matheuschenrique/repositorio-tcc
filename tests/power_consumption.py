import matplotlib.pyplot as plt
import pandas as pd

TENSAO = 5  # Volts

current_mqtt = [
    64.5,
    63.8,
    64.2,
    80.5,
    64.1,
    64.3,
    64.4,
    79.2,
    64.6,
    64.7,
    89.5,
    64.8,
    64.9,
    64.3,
    96.2,
    64.4,
    64.5,
    73.1,
    64.6,
    64.7,
    73.6,
    64.8,
    64.9,
    88.5,
    65.0,
    65.1,
    63.9,
    64.0,
    79.0,
    64.1,
]

current_http = [
    72.5,
    75.8,
    73.2,
    103.5,
    72.1,
    73.3,
    75.4,
    102.2,
    72.6,
    72.7,
    110.5,
    72.8,
    72.9,
    73.3,
    116.2,
    73.4,
    73.5,
    83.1,
    73.6,
    73.7,
    83.6,
    73.8,
    73.9,
    108.5,
    74.0,
    74.1,
    72.9,
    73.0,
    102.0,
    73.1,
]

current = current_http

df_current = pd.DataFrame({
    "Tempo (s)": range(0, len(current)),
    "Corrente (mA)": current
})


# Plot do gráfico corrente x tempo
plt.figure(figsize=(12, 6))
plt.plot(df_current["Tempo (s)"], df_current["Corrente (mA)"], marker='o', linestyle='-')
plt.xlabel("Tempo (s)")
plt.ylabel("Corrente (mA)")
plt.grid(True)
plt.tight_layout()
plt.show()

avg_power = df_current["Corrente (mA)"].mean() * TENSAO

print("Potência média [mW]:", avg_power)
