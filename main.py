import osmnx as ox
import networkx as nx
import folium
import webbrowser

print("=" * 40)
print("İSTANBUL EN KISA ROTA SİSTEMİ")
print("=" * 40)

try:
    start_address = input("Başlangıç adresi: ")
    end_address = input("Bitiş adresi: ")

    print("\nAdresler bulunuyor...")

    start_point = ox.geocode(start_address + ", Istanbul, Turkey")
    end_point = ox.geocode(end_address + ", Istanbul, Turkey")

    print("İstanbul yol ağı indiriliyor...")

    G = ox.graph_from_place(
        "Istanbul, Turkey",
        network_type="drive"
    )

    print("En yakın noktalar bulunuyor...")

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

    print("En kısa rota hesaplanıyor...")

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

    average_speed = 35
    time_minutes = (distance_km / average_speed) * 60

    route_coords = []

    for node in route:
        route_coords.append(
            (
                G.nodes[node]["y"],
                G.nodes[node]["x"]
            )
        )

    center_lat = (
        start_point[0] + end_point[0]
    ) / 2

    center_lon = (
        start_point[1] + end_point[1]
    ) / 2

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=12
    )

    folium.PolyLine(
        route_coords,
        color="blue",
        weight=6,
        tooltip="En Kısa Rota"
    ).add_to(m)

    folium.Marker(
        start_point,
        popup=f"Başlangıç\n{start_address}",
        icon=folium.Icon(color="green")
    ).add_to(m)

    folium.Marker(
        end_point,
        popup=f"Bitiş\n{end_address}",
        icon=folium.Icon(color="red")
    ).add_to(m)

    info = f"""
    <h3>Rota Bilgileri</h3>

    <b>Başlangıç:</b> {start_address}<br>

    <b>Bitiş:</b> {end_address}<br>

    <b>Mesafe:</b> {distance_km:.2f} km<br>

    <b>Tahmini Süre:</b> {time_minutes:.1f} dakika
    """

    folium.Marker(
        route_coords[len(route_coords)//2],
        popup=folium.Popup(info, max_width=300)
    ).add_to(m)

    m.save("trafik_haritasi.html")

    print("\n" + "=" * 40)
    print("SONUÇ")
    print("=" * 40)
    print(f"Mesafe: {distance_km:.2f} km")
    print(f"Tahmini Süre: {time_minutes:.1f} dakika")
    print("=" * 40)

    webbrowser.open("trafik_haritasi.html")

except Exception as e:
    print("\nHATA OLUŞTU")
    print(e)