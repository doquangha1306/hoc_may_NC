import unittest

from chatbot import chatbot_reply


class ChatTests(unittest.TestCase):
    def test_questions(self):
        for question, expected in [
            ("BMI được tính như thế nào?", "chiều cao"),
            ("Cách đọc chỉ số huyết áp?", "tâm trương"),
            ("cholesterol là gì?", "LDL"),
            ("Các mức đường huyết có ý nghĩa gì?", "gluc"),
            ("Mô hình dự báo nguy cơ thế nào?", "18 đặc trưng"),
            ("LDL va HDL co gi khac nhau", "gan"),
            ("cao huyet ap an gi", "DASH"),
            ("HUYẾT ÁP bao nhiêu là bình thường?", "dưới 120"),
            ("huyet ap cao co nguy hiem khong", "WHO"),
            ("cach do huyet ap tai nha", "vòng bít"),
            ("Suy tim là gì?", "bơm máu"),
            ("cách phòng tránh đột quỵ", "giảm nguy cơ"),
            ("Ngày 15/12 tôi đi đo huyết áp", "tâm thu"),
            ("hip-hop", "chưa hiểu"),
            ("nhip tim khi nghi", "60–100"),
            ("HBA1C la gi", "ba tháng"),
            ("Uống bia", "rượu bia"),
            ("Thuật toán của mô hình", "XGBoost"),
            ("Tập thể dục bao lâu", "150 phút"),
            ("", "chưa hiểu"),
        ]:
            with self.subTest(question=question):
                self.assertIn(expected, chatbot_reply(question))

    def test_bmi(self):
        for q in ["tính BMI 1m70 65kg", "cao 170 cm, nặng 65 kg", "65kg, cao 1,70m", "1.70 m 65 kg"]:
            with self.subTest(q=q):
                self.assertIn("22,5 kg/m²", chatbot_reply(q))
                self.assertIn("BMI tính được", chatbot_reply(q))
        self.assertIn("kiểm tra", chatbot_reply("BMI 0cm 80kg"))
        self.assertIn("23,9 kg/m²", chatbot_reply("BMI cao 165cm 65kg"))

    def test_blood_pressure(self):
        self.assertIn("tâm thu **130**", chatbot_reply("130 / 85 nghĩa là gì"))
        self.assertIn("kiểm tra", chatbot_reply("80/120"))
        self.assertIn("chỉ số thấp", chatbot_reply("85/55"))
        self.assertIn("WHO", chatbot_reply("145/85"))
        self.assertIn("WHO", chatbot_reply("125/95"))
        self.assertIn("rất cao", chatbot_reply("190/95 và 130/80"))
        self.assertIn("rất cao", chatbot_reply("150/125"))

    def test_priority(self):
        for q in ["dau nguc, BMI 24", "Khó thở, thuốc gì?", "tay yếu một bên", "130/85 nhung noi kho",
                  "đột quỵ", "dấu hiệu nhồi máu cơ tim", "chóng mặt méo miệng"]:
            with self.subTest(q=q):
                self.assertIn("115", chatbot_reply(q))
        self.assertIn("liều", chatbot_reply("huyết áp cao uống thuốc gì"))

    def test_context(self):
        history = [("huyết áp là gì?", "")]
        self.assertIn("vòng bít", chatbot_reply("đo thế nào?", history))
        self.assertIn("LDL", chatbot_reply("Còn mỡ máu?", history))
        history.append(("Còn mỡ máu?", ""))
        self.assertIn("giảm LDL", chatbot_reply("làm sao để giảm", history))
        self.assertNotIn("giảm LDL", chatbot_reply("làm sao để giảm"))


if __name__ == "__main__":
    unittest.main()
