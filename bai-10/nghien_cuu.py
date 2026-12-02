"""Nghiên cứu mở rộng: đo tốc độ Timsort (sorted) trên 200.000 số và minh họa tính ổn định."""
import random
import timeit


def measure_sorted(data, number=3):
    """Đo thời gian chạy trung bình một lần sorted(data) theo ms."""
    return timeit.timeit(lambda: sorted(data), number=number) * 1000 / number


def main():
    n = 200000
    rng = random.Random(42)

    random_data = [rng.randint(0, 1000000) for _ in range(n)]
    sorted_data = list(range(n))
    reversed_data = list(range(n, 0, -1))

    # Đã xếp nhưng đảo ngẫu nhiên 1% vị trí (1.000 cặp = 2.000 vị trí trong 200.000 số)
    nearly_sorted = list(range(n))
    swap_pairs = n // 200
    for _ in range(swap_pairs):
        i = rng.randrange(n)
        j = rng.randrange(n)
        nearly_sorted[i], nearly_sorted[j] = nearly_sorted[j], nearly_sorted[i]

    cases = [
        ("Ngẫu nhiên", random_data),
        ("Đã xếp", sorted_data),
        ("Xếp ngược", reversed_data),
        ("Đã xếp, đảo 1%", nearly_sorted),
    ]

    print(f"Đo sorted() trên {n} số:")
    print("Dữ liệu | Thời gian trung bình (ms)")
    for label, data in cases:
        ms = measure_sorted(data)
        print(f"{label} | {ms:.2f}")

    # Minh họa tính ổn định của Timsort với ví dụ nhiều người bằng điểm
    print("\nMinh họa tính ổn định khi bằng điểm:")
    sample = [
        ["An", 2000],
        ["Bình", 2500],
        ["Chi", 2000],
        ["Dũng", 2500],
        ["Em", 2000],
    ]
    print("Thứ tự đăng ký ban đầu:", sample)
    ranked = sorted(sample, key=lambda p: p[1], reverse=True)
    print("Sau khi sorted theo điểm giảm dần:", ranked)
    print("Nhận xét: Bình vẫn đứng trước Dũng (cùng 2500); An, Chi, Em giữ nguyên thứ tự (cùng 2000).")


if __name__ == "__main__":
    main()
