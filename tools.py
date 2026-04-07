from langchain_core.tools import tool


FLIGHTS_DB = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1450000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2800000, "class": "business"},
        {"airline": "VietJet Air", "departure": "08:30", "arrival": "09:50", "price": 890000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "11:00", "arrival": "12:20", "price": 1200000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2100000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "10:00", "arrival": "12:15", "price": 1350000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "16:00", "arrival": "18:15", "price": 1100000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1600000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "07:30", "arrival": "09:40", "price": 950000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "12:00", "arrival": "14:10", "price": 1300000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3200000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1300000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "13:00", "arrival": "14:20", "price": 780000, "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1100000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "15:00", "arrival": "16:00", "price": 650000, "class": "economy"},
    ],
}

HOTELS_DB = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury", "stars": 5, "price_per_night": 1800000, "area": "Mỹ Khê", "rating": 4.5},
        {"name": "Sala Danang Beach", "stars": 4, "price_per_night": 1200000, "area": "Mỹ Khê", "rating": 4.3},
        {"name": "Fivitel Danang", "stars": 3, "price_per_night": 650000, "area": "Sơn Trà", "rating": 4.1},
        {"name": "Memory Hostel", "stars": 2, "price_per_night": 250000, "area": "Hải Châu", "rating": 4.6},
        {"name": "Christina's Homestay", "stars": 2, "price_per_night": 350000, "area": "An Thượng", "rating": 4.7},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort", "stars": 5, "price_per_night": 3500000, "area": "Bãi Dài", "rating": 4.4},
        {"name": "Sol by Meliá", "stars": 4, "price_per_night": 1500000, "area": "Bãi Trường", "rating": 4.2},
        {"name": "Lahana Resort", "stars": 3, "price_per_night": 800000, "area": "Dương Đông", "rating": 4.0},
        {"name": "9Station Hostel", "stars": 2, "price_per_night": 200000, "area": "Dương Đông", "rating": 4.5},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel", "stars": 5, "price_per_night": 2800000, "area": "Quận 1", "rating": 4.3},
        {"name": "Liberty Central", "stars": 4, "price_per_night": 1400000, "area": "Quận 1", "rating": 4.1},
        {"name": "Cochin Zen Hotel", "stars": 3, "price_per_night": 550000, "area": "Quận 3", "rating": 4.4},
        {"name": "The Common Room", "stars": 2, "price_per_night": 180000, "area": "Quận 1", "rating": 4.6},
    ],
}


# ============================================================
# Helper
# ============================================================

def format_price(price: int) -> str:
    return f"{price:,}".replace(",", ".") + "đ"


# ============================================================
# TOOL 1 - SEARCH FLIGHTS
# ============================================================

@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Tìm chuyến bay giữa hai thành phố.
    Nếu không có chiều thuận sẽ thử chiều ngược lại.
    """

    key = (origin, destination)
    reverse_key = (destination, origin)

    flights = FLIGHTS_DB.get(key)
    reversed_route = False

    if not flights:
        flights = FLIGHTS_DB.get(reverse_key)
        reversed_route = True

    if not flights:
        return f"Không tìm thấy chuyến bay từ {origin} đến {destination}."

    flights = sorted(flights, key=lambda x: x["price"])

    result = []

    if reversed_route:
        result.append(
            f"Không có chuyến bay từ {origin} → {destination}, hiện tại chỉ có chuyến bay từ {destination} → {origin}:"
        )

    result.append(f"Các chuyến bay từ {origin} đến {destination}:")

    for idx, flight in enumerate(flights, start=1):
        result.append(
            f"{idx}. {flight['airline']} | "
            f"{flight['departure']} - {flight['arrival']} | "
            f"{flight['class']} | "
            f"{format_price(flight['price'])}"
        )

    cheapest = flights[0]
    result.append(
        f"\nGợi ý tiết kiệm nhất: {cheapest['airline']} lúc {cheapest['departure']} "
        f"với giá {format_price(cheapest['price'])}."
    )

    return "\n".join(result)


# ============================================================
# TOOL 2 - SEARCH HOTELS
# ============================================================

@tool
def search_hotels(city: str, max_price_per_night: int = 99999999) -> str:
    """
    Tìm khách sạn tại thành phố, lọc theo giá tối đa mỗi đêm.
    """

    hotels = HOTELS_DB.get(city)

    if not hotels:
        return f"Không tìm thấy dữ liệu khách sạn tại {city}."

    filtered_hotels = [
        hotel for hotel in hotels
        if hotel["price_per_night"] <= max_price_per_night
    ]

    if not filtered_hotels:
        return (
            f"Không tìm thấy khách sạn tại {city} với giá dưới "
            f"{format_price(max_price_per_night)}/đêm. Hãy thử tăng ngân sách."
        )

    filtered_hotels = sorted(
        filtered_hotels,
        key=lambda x: (-x["rating"], x["price_per_night"])
    )

    result = [
        f"Khách sạn tại {city} dưới {format_price(max_price_per_night)}/đêm:"
    ]

    for idx, hotel in enumerate(filtered_hotels, start=1):
        result.append(
            f"{idx}. {hotel['name']} | "
            f"{hotel['stars']}★ | "
            f"{hotel['area']} | "
            f"Rating {hotel['rating']} | "
            f"{format_price(hotel['price_per_night'])}/đêm"
        )

    best = filtered_hotels[0]
    result.append(
        f"\nGợi ý nổi bật: {best['name']} ({best['rating']}★) "
        f"ở {best['area']} với giá {format_price(best['price_per_night'])}/đêm."
    )

    return "\n".join(result)


# ============================================================
# TOOL 3 - CALCULATE BUDGET
# ============================================================

@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """
    Tính toán ngân sách còn lại.

    expenses ví dụ:
    'vé_máy_bay:890000,khách_sạn:650000,ăn_uống:300000'
    """

    try:
        expense_items = {}

        for item in expenses.split(","):
            item = item.strip()

            if not item:
                continue

            if ":" not in item:
                return (
                    "Lỗi format expenses. Mỗi khoản phải có dạng 'tên:số_tiền'. "
                    "Ví dụ: 'vé_máy_bay:890000,khách_sạn:650000'"
                )

            name, value = item.split(":", 1)
            name = name.strip()
            value = value.strip().replace(".", "")

            if not value.isdigit():
                return f"Số tiền không hợp lệ cho khoản '{name}': {value}"

            expense_items[name] = int(value)

        total_expenses = sum(expense_items.values())
        remaining = total_budget - total_expenses

        result = ["Bảng chi phí:"]

        for name, amount in expense_items.items():
            pretty_name = name.replace("_", " ").capitalize()
            result.append(f"- {pretty_name}: {format_price(amount)}")

        result.extend([
            "--------------------",
            f"Tổng chi: {format_price(total_expenses)}",
            f"Ngân sách: {format_price(total_budget)}",
        ])

        if remaining >= 0:
            result.append(f"Còn lại: {format_price(remaining)}")
        else:
            result.append(
                f"Vượt ngân sách {format_price(abs(remaining))}! Cần điều chỉnh."
            )

        return "\n".join(result)

    except Exception as e:
        return f"Lỗi khi tính ngân sách: {str(e)}"


# ============================================================
# Ví dụ test nhanh
# ============================================================

if __name__ == "__main__":
    print(search_flights.invoke({
        "origin": "Hà Nội",
        "destination": "Đà Nẵng"
    }))

    print("\n" + "=" * 50 + "\n")

    print(search_hotels.invoke({
        "city": "Đà Nẵng",
        "max_price_per_night": 700000
    }))

    print("\n" + "=" * 50 + "\n")

    print(calculate_budget.invoke({
        "total_budget": 5000000,
        "expenses": "vé_máy_bay:890000,khách_sạn:650000,ăn_uống:500000"
    }))
