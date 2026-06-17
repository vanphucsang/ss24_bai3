# PHẦN 1: PHÂN TÍCH THIẾT KẾ (CODE REVIEW & ARCHITECTURE)

# point_value_vnd là chính sách chung của toàn hệ thống — không thuộc
# riêng về bất kỳ thẻ thành viên nào. Khai báo nó ở cấp Class đảm bảo:
#
#   - Chỉ tồn tại MỘT bản duy nhất trong bộ nhớ, dùng chung cho mọi object.
#   - Khi Chức năng 5 gọi update_point_value(cls, new_value), nó cập nhật
#     đúng vào Class, tức là TẤT CẢ các thẻ đang tồn tại đều thấy tỷ giá
#     mới ngay lập tức mà không cần làm gì thêm.
#
# Nếu khai báo trong __init__ (self.point_value_vnd = 1000):
#   - Mỗi object giữ bản sao riêng của mình.
#   - Chức năng 5 dù có thay đổi Class.point_value_vnd thì các object đã
#     tạo ra trước đó vẫn dùng giá trị cũ trong self.point_value_vnd.
#   - Tỷ giá khuyến mãi sẽ không được áp dụng đồng nhất — vi phạm nghiệp vụ.


# Hàm này chỉ nhận một chuỗi mã thẻ và kiểm tra định dạng bằng quy tắc
# cố định (RE hoặc string logic) — không cần truy cập dữ liệu của bất kỳ
# object hay class nào. Dùng @staticmethod vì:
#
#   - Không cần self (không có object), không cần cls (không cần Class).
#   - Có thể gọi trực tiếp: MemberCard.is_valid_card_id("RC03") ngay trước
#     khi tạo object — đây chính là mục đích: kiểm tra TRƯỚC KHI khởi tạo.
#
# Nếu dùng instance method, buộc phải tạo object trước rồi mới kiểm tra
# — logic ngược hoàn toàn: tạo thẻ xong mới biết mã thẻ hợp lệ hay không.


# Với points là public, bất kỳ đoạn code nào (kể cả lỗi của thu ngân)
# đều có thể gán thẳng: card.points = 99999 hoặc card.points = -50.
# Không có bộ lọc nào ngăn được điều đó.
#
# Khi đổi thành __points (Name Mangling):
#   - Python tự động đổi tên thành _MemberCard__points bên trong,
#     khiến code bên ngoài không thể truy cập trực tiếp.
#   - Điểm chỉ được thay đổi thông qua earn_points() và redeem_points(),
#     2 hàm này có logic kiểm tra điều kiện nghiệp vụ đầy đủ.
#   - Loại bỏ hoàn toàn nguy cơ gian lận điểm hoặc dữ liệu rác lọt
#     vào hệ thống — đúng yêu cầu bảo mật của ban giám đốc.



import re
class MemberCard:
    point_value_vnd = 1000

    def __init__(self, card_id, name):
        self.card_id = card_id
        self.name = name.title()          
        self.__points = 0
        self.__tier = "Standard"

    @property
    def points(self):
        return self.__points

    @property
    def tier(self):
        return self.__tier

    @staticmethod
    def is_valid_card_id(card_id):
        """Mã thẻ hợp lệ: bắt đầu bằng 'RC' (hoa) + đúng 2 chữ số. VD: RC01, RC99."""
        return bool(re.fullmatch(r"RC\d{2}", card_id))

    @classmethod
    def update_point_value(cls, new_value):
        cls.point_value_vnd = new_value

    def earn_points(self, bill_amount):
        """Tích điểm: cứ 10,000 VNĐ = 1 điểm. Tự động thăng hạng VIP nếu đủ điều kiện."""
        earned = int(bill_amount // 10000)
        self.__points += earned

        upgraded = False
        if self.__points >= 100 and self.__tier != "VIP":
            self.__tier = "VIP"
            upgraded = True

        print(f"\nKhách hàng: {self.name}")
        print(f"Hóa đơn: {bill_amount:,.0f} VNĐ")
        print(f"Số điểm được tích: {earned}")
        print(f"Tổng điểm hiện tại: {self.__points}")
        if upgraded:
            print(f"\nChúc mừng! Khách hàng đã được nâng hạng lên VIP.")
        print(f"Hạng thẻ hiện tại: {self.__tier}")

    def redeem_points(self, points_to_use):
        """Đổi điểm lấy ưu đãi. Từ chối nếu số điểm không hợp lệ hoặc vượt quá số có."""
        if points_to_use <= 0 or points_to_use > self.__points:
            print(f"\nKhông thể đổi điểm!")
            print(f"Số điểm muốn sử dụng vượt quá số điểm hiện có.")
            print(f"Điểm hiện tại của khách: {self.__points}")
            print(f"Điểm cũ được giữ nguyên:")
            print(f"Số điểm sau giao dịch: {self.__points}")
            return

        discount = points_to_use * MemberCard.point_value_vnd
        self.__points -= points_to_use
        print(f"\nĐã trừ {points_to_use} điểm.")
        print(f"Khách hàng được giảm giá {discount:,} VNĐ vào hóa đơn!")
        print(f"Số điểm còn lại: {self.__points}")
        print(f"Hạng thẻ hiện tại: {self.__tier}")


def find_card(cards_database, card_id):
    """Tìm thẻ theo mã. Trả về object hoặc None."""
    for card in cards_database:
        if card.card_id == card_id:
            return card
    return None


def main():
    # Dữ liệu mẫu khởi đầu
    cards_database = [
        MemberCard("RC01", "Nguyen Van A"),
        MemberCard("RC02", "Tran Thi B"),
    ]
    # Gán điểm mẫu trực tiếp qua name mangling để seed data (chỉ dùng nội bộ)
    cards_database[0]._MemberCard__points = 150
    cards_database[0]._MemberCard__tier = "VIP"
    cards_database[1]._MemberCard__points = 20

    while True:
        print("\n===== HỆ THỐNG THẺ THÀNH VIÊN RIKKEI COFFEE =====")
        print("1. Xem danh sách thẻ thành viên")
        print("2. Đăng ký thẻ mới")
        print("3. Khách mua hàng (Tích điểm)")
        print("4. Khách dùng điểm (Đổi ưu đãi)")
        print("5. Cập nhật tỷ giá quy đổi điểm (Hệ thống)")
        print("6. Thoát chương trình")
        print("=" * 50)
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            print("\n--- DANH SÁCH THẺ THÀNH VIÊN ---")
            if not cards_database:
                print("Chưa có thẻ thành viên nào trong hệ thống.")
            else:
                for i, card in enumerate(cards_database, 1):
                    print(
                        f"{i}. Mã: {card.card_id} | "
                        f"Tên: {card.name:<15} | "
                        f"Điểm: {card.points:<4} | "
                        f"Hạng: {card.tier}"
                    )

        elif choice == "2":
            print("\n--- ĐĂNG KÝ THẺ THÀNH VIÊN MỚI ---")
            card_id = input("Nhập mã thẻ: ").strip()

            # Kiểm tra định dạng bằng static method (không cần object)
            if not MemberCard.is_valid_card_id(card_id):
                print(f"\nMã thẻ '{card_id}' không đúng định dạng!")
                print("Mã thẻ phải bắt đầu bằng 'RC' và theo sau là đúng 2 chữ số (VD: RC01).")
                continue

            # Kiểm tra trùng mã
            if find_card(cards_database, card_id):
                print(f"\nMã thẻ đã tồn tại trong hệ thống!")
                print("Vui lòng kiểm tra lại.")
                continue

            name = input("Nhập tên khách hàng: ").strip()
            if not name:
                print("Tên khách hàng không được để trống!")
                continue

            new_card = MemberCard(card_id, name)
            cards_database.append(new_card)
            print(f"\nĐăng ký thẻ thành viên thành công!")
            print(f"Mã thẻ: {new_card.card_id}")
            print(f"Tên khách hàng: {new_card.name}")
            print(f"Điểm ban đầu: {new_card.points}")
            print(f"Hạng thẻ: {new_card.tier}")

        elif choice == "3":
            print("\n--- KHÁCH MUA HÀNG - TÍCH ĐIỂM ---")
            card_id = input("Nhập mã thẻ: ").strip()
            card = find_card(cards_database, card_id)
            if not card:
                print(f"Không tìm thấy thẻ '{card_id}' trong hệ thống!")
                continue

            try:
                bill_amount = float(input("Nhập tổng tiền hóa đơn: ").strip())
                if bill_amount <= 0:
                    print("Số tiền hóa đơn phải lớn hơn 0!")
                    continue
            except ValueError:
                print("Số tiền không hợp lệ! Vui lòng nhập số.")
                continue

            card.earn_points(bill_amount)

        elif choice == "4":
            print("\n--- KHÁCH DÙNG ĐIỂM - ĐỔI ƯU ĐÃI ---")
            card_id = input("Nhập mã thẻ: ").strip()
            card = find_card(cards_database, card_id)
            if not card:
                print(f"Không tìm thấy thẻ '{card_id}' trong hệ thống!")
                continue

            try:
                points_to_use = int(input("Nhập số điểm muốn sử dụng: ").strip())
            except ValueError:
                print("Số điểm không hợp lệ! Vui lòng nhập số nguyên.")
                continue

            card.redeem_points(points_to_use)

        elif choice == "5":
            print("\n--- CẬP NHẬT TỶ GIÁ QUY ĐỔI ĐIỂM ---")
            print(f"Tỷ giá hiện tại: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")
            try:
                new_value = int(input("Nhập tỷ giá mới cho 1 điểm: ").strip())
                if new_value <= 0:
                    print("Tỷ giá phải là số nguyên dương!")
                    continue
            except ValueError:
                print("Tỷ giá không hợp lệ! Vui lòng nhập số nguyên.")
                continue

            MemberCard.update_point_value(new_value)
            print(f"\nCập nhật tỷ giá thành công!")
            print(f"Tỷ giá mới: 1 điểm = {MemberCard.point_value_vnd:,} VNĐ")

        elif choice == "6":
            print("\nCảm ơn bạn đã sử dụng hệ thống thẻ thành viên Rikkei Coffee!")
            break

        else:
            print("Lựa chọn không hợp lệ! Vui lòng chọn từ 1 đến 6.")


if __name__ == "__main__":
    main()