from pathlib import Path
import pandas as pd

games = pd.read_csv("data/raw/games.csv")
clubs = pd.read_csv("data/raw/clubs.csv")

giai = ["GB1","ES1","L1","IT1","FR1"]

games_mau = []

for ma in giai:
    df = games[games["competition_id"] == ma]
    nan = df[(df["season"] == 2020) & df.isna().any(axis=1)]
    mau = pd.concat([nan.head(2),df])
    games_mau.append(mau.drop_duplicates().head(6))

games_mau = pd.concat(games_mau) # Gộp lại thành 30 dòng cho 5 giải

clubs_mau = pd.concat([
    clubs[clubs["domestic_competition_id"] == ma].head(6)
    for ma in giai
])

# Kiem tra du lieu
assert len(games_mau) == 30
assert len(clubs_mau) == 30
assert ((games_mau["season"] == 2020)
        & games_mau.isna().any(axis=1)).any()

# Luu file mau
folder = Path("tests/du_lieu_mau")
folder.mkdir(parents=True, exist_ok=True)

games_mau.to_csv(folder / "games_mau.csv", index=False , encoding = "utf-8-sig")
clubs_mau.to_csv(folder / "clubs_mau.csv", index=False , encoding = "utf-8-sig")

# Kiem tra kich thuoc
for file in folder.glob("*_mau.csv"):
    assert file.stat().st_size < 100000
    print(file.name, file.stat().st_size / 1000, "KB")

print("Hoan thanh!")

