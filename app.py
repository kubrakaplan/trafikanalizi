from flask import Flask, render_template, request
import osmnx as ox
import networkx as nx
import folium

app = Flask(__name__)

print("İstanbul yol ağı yükleniyor...")

G = ox.graph_from_place(
    "Istanbul, Turkey",
    network_type="drive"
)

print("Yol ağı hazır!")

@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        try:
            start_address = request.form["baslangic"]
            end_address = request.form["bitis"]

            print("Yeni harita oluşturuluyor...")
            print("Başlangıç:", start_address)
            print("Bitiş:", end_address)

            start_point = ox.geocode(
                f"{start_address}, Istanbul, Turkey"
            )

            end_point = ox.geocode(
                f"{end_address}, Istanbul, Turkey"
            )

            start_node = ox.distance.nearest_nodes(
                G,
                start_point[1],
                start_point[0]
            )

            end_node = ox.distance.nearest_nodes(
                G,
                end_point[1],
                end_point[0]
            )

            route = nx.shortest_path(
                G,
                start_node,
                end_node,
                weight="length"
            )

            distance = nx.shortest_path_length(
                G,
                start_node,
                end_node,
                weight="length"
            )

            distance_km = distance / 1000
            time_minutes = (distance_km / 35) * 60

            route_coords = [
                (G.nodes[node]["y"], G.nodes[node]["x"])
                for node in route
            ]

            m = folium.Map(
                location=start_point,
                zoom_start=12
            )

            folium.PolyLine(
                route_coords,
                color="blue",
                weight=6
            ).add_to(m)

            folium.Marker(
                start_point,
                popup=f"Başlangıç: {start_address}",
                icon=folium.Icon(color="green")
            ).add_to(m)

            folium.Marker(
                end_point,
                popup=f"Bitiş: {end_address}",
                icon=folium.Icon(color="red")
            ).add_to(m)

            info = f"""
            <h3>Rota Bilgileri</h3>
            <b>Başlangıç:</b> {start_address}<br>
            <b>Bitiş:</b> {end_address}<br>
            <b>Mesafe:</b> {distance_km:.2f} km<br>
            <b>Süre:</b> {time_minutes:.1f} dk
            """

            folium.Marker(
                route_coords[len(route_coords)//2],
                popup=folium.Popup(info, max_width=300)
            ).add_to(m)

            # HER SEFERİNDE AYNI DOSYANIN ÜZERİNE YAZ
            m.save("templates/harita.html")

            return render_template("harita.html")

        except Exception as e:
            return f"""
            <h2>Hata Oluştu</h2>
            <p>{e}</p>
            <br>
            <a href="/">Geri Dön</a>
            """

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)