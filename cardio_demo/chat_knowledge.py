"""Nội dung tra cứu tại chỗ. Chỉ mở tài liệu bên ngoài khi người dùng bấm liên kết."""

SOURCES = {
    "heart": ("WHO · Tim mạch", "https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-%28cvds%29"),
    "bp": ("WHO · Tăng huyết áp", "https://www.who.int/news-room/fact-sheets/detail/hypertension"),
    "measure": ("AHA · Đo huyết áp", "https://www.heart.org/en/health-topics/high-blood-pressure/understanding-blood-pressure-readings/monitoring-your-blood-pressure-at-home"),
    "low": ("NHS · Huyết áp thấp", "https://www.nhs.uk/conditions/low-blood-pressure-hypotension/"),
    "urgent": ("AHA · Dấu hiệu cấp cứu", "https://www.heart.org/en/about-us/heart-attack-and-stroke-symptoms"),
    "phone": ("Cấp cứu tại Việt Nam", "https://www.gov.uk/foreign-travel-advice/vietnam/getting-help"),
    "bmi": ("CDC · BMI", "https://www.cdc.gov/bmi/about/index.html"),
    "weight": ("CDC · Phân loại BMI", "https://www.cdc.gov/bmi/adult-calculator/bmi-categories.html"),
    "fat": ("CDC · Mỡ máu", "https://www.cdc.gov/cholesterol/about/ldl-and-hdl-cholesterol-and-triglycerides.html"),
    "sugar": ("CDC · Đường huyết và tim", "https://www.cdc.gov/diabetes/diabetes-complications/diabetes-and-your-heart.html"),
    "a1c": ("CDC · HbA1c", "https://www.cdc.gov/diabetes/diabetes-testing/prediabetes-a1c-test.html"),
    "pulse": ("AHA · Nhịp tim", "https://www.heart.org/en/healthy-living/fitness/fitness-basics/target-heart-rates"),
    "rhythm": ("AHA · Rối loạn nhịp", "https://www.heart.org/en/health-topics/arrhythmia/about-arrhythmia"),
    "beats": ("NHS · Hồi hộp", "https://www.nhs.uk/symptoms/heart-palpitations/"),
    "failure": ("CDC · Suy tim", "https://www.cdc.gov/heart-disease/about/heart-failure.html"),
    "diet": ("NIH · Chế độ ăn DASH", "https://www.nhlbi.nih.gov/health/dash-eating-plan"),
    "exercise": ("CDC · Vận động", "https://www.cdc.gov/physical-activity-basics/guidelines/adults.html"),
    "habits": ("CDC · Phòng tăng huyết áp", "https://www.cdc.gov/high-blood-pressure/prevention/index.html"),
    "meds": ("AHA · Dùng thuốc", "https://www.heart.org/en/health-topics/high-blood-pressure/changes-you-can-make-to-manage-high-blood-pressure/types-of-blood-pressure-medications"),
}


def cited(body, *sources):
    links = [f"[{SOURCES[key][0]}]({SOURCES[key][1]})" for key in sources]
    return body.strip() + "\n\n" + "  ·  ".join(links)


ANSWERS = {
    "urgent": cited(
        "**Nếu có dấu hiệu cảnh báo, hãy gọi cấp cứu ngay (115 tại Việt Nam hoặc số cấp cứu địa phương).** "
        "Đừng chờ chatbot hay kết quả dự báo.\n\n"
        "- Đau hoặc bóp nghẹt ngực, khó thở, vã mồ hôi lạnh hoặc ngất có thể là dấu hiệu cấp cứu.\n"
        "- Đột ngột méo miệng, yếu một bên người, nói khó hoặc mất thị lực có thể báo hiệu đột quỵ. "
        "Cần cấp cứu ngay cả khi các dấu hiệu này đã hết.",
        "urgent", "phone"),
    "stroke": cited(
        "**Đột quỵ** xảy ra khi mạch máu não bị tắc hoặc vỡ. Hãy chú ý nếu một bên mặt đột ngột xệ xuống, "
        "một tay yếu đi, người bệnh nói khó, mất thăng bằng hoặc nhìn mờ đột ngột.\n\n"
        "**Gọi cấp cứu ngay (115 tại Việt Nam)** nếu nghi đột quỵ, kể cả khi triệu chứng biến mất.",
        "urgent", "heart", "phone"),
    "attack": cited(
        "**Nhồi máu cơ tim** thường xảy ra khi dòng máu đến một phần cơ tim bị chặn. "
        "Có thể thấy ngực bị đè nặng, đau lan tới tay, hàm hoặc lưng, khó thở, buồn nôn hay vã mồ hôi lạnh.\n\n"
        "**Nếu nghi ngờ, hãy gọi cấp cứu ngay (115 tại Việt Nam).**",
        "urgent", "heart", "phone"),
    "failure": cited(
        "**Suy tim** là tình trạng tim bơm máu không đủ đáp ứng nhu cầu của cơ thể. Tim vẫn có thể đang đập. "
        "Dấu hiệu thường gặp gồm hụt hơi khi sinh hoạt hoặc nằm xuống, phù chân và tăng cân do tích dịch. "
        "Nên đi khám để tìm nguyên nhân. Nếu đột ngột khó thở hoặc đau ngực, hãy gọi cấp cứu ngay.",
        "failure", "urgent"),
    "heart": cited(
        "**Bệnh tim mạch** là tên chung cho các bệnh ở tim và mạch máu. Ví dụ, bệnh mạch vành ảnh hưởng "
        "đến mạch nuôi cơ tim, còn đột quỵ liên quan đến mạch máu não.\n\n"
        "Một số bệnh diễn tiến âm thầm. Huyết áp cao, mỡ máu cao, đường huyết cao, hút thuốc, ít vận động "
        "và tiền sử gia đình đều là những yếu tố cần lưu ý.",
        "heart"),
    "prevention": cited(
        "**Để giảm nguy cơ tim mạch**, hãy ưu tiên những việc có thể duy trì đều đặn.\n\n"
        "- Tránh thuốc lá, hạn chế rượu bia, ăn ít muối và thêm rau quả.\n"
        "- Vận động phù hợp với sức khỏe và ngủ đủ.\n"
        "- Theo dõi huyết áp, trao đổi với bác sĩ về việc kiểm tra mỡ máu và đường huyết. "
        "Dùng thuốc theo đơn nếu đã được kê.",
        "heart", "habits"),
    "pressure": cited(
        "**Huyết áp** là áp lực máu lên thành mạch. Ví dụ với **120/80 mmHg**\n\n"
        "- **120** là huyết áp tâm thu (`ap_hi`), khi tim co bóp.\n"
        "- **80** là huyết áp tâm trương (`ap_lo`), khi tim nghỉ giữa hai nhịp.\n\n"
        "Bạn có thể nhập một cặp số như **130/85** để xem cách đọc. Một lần đo chưa đủ để chẩn đoán.",
        "bp"),
    "high": cited(
        "**Tăng huyết áp thường không có triệu chứng rõ.** Theo WHO, ở người lớn, nếu đo vào hai ngày khác nhau "
        "và cả hai ngày có tâm thu từ **140 mmHg** hoặc tâm trương từ **90 mmHg**, cần được đánh giá về tăng huyết áp. "
        "Mục tiêu điều trị có thể khác nhau tùy người.\n\n"
        "Tăng huyết áp kéo dài làm tăng nguy cơ đột quỵ, bệnh tim và tổn thương thận.",
        "bp"),
    "low": cited(
        "**Huyết áp thấp** thường được nói tới khi số đo dưới 90/60 mmHg. Một số người không có triệu chứng. "
        "Nếu hay choáng khi đứng dậy, hãy thay đổi tư thế từ từ và đi khám nếu tình trạng lặp lại.",
        "low"),
    "measure": cited(
        "**Cách đo huyết áp tại nhà**\n\n"
        "1. Tránh cà phê, hút thuốc và tập thể dục trong 30 phút trước khi đo. Ngồi yên ít nhất 5 phút.\n"
        "2. Quấn vòng bít vừa cỡ lên bắp tay trần, kê tay ngang tim và không nói chuyện.\n"
        "3. Đo hai lần cách nhau một phút, ghi lại cả hai kết quả cùng thời điểm đo.",
        "measure"),
    "bmi": cited(
        "**BMI = cân nặng (kg) / chiều cao (m)²**. Ví dụ, 65 kg và 1,70 m cho BMI khoảng **22,5 kg/m²**.\n\n"
        "Ở người từ 20 tuổi, CDC dùng các khoảng dưới 18,5 (thiếu cân), 18,5 đến dưới 25 (cân nặng khỏe mạnh), "
        "25 đến dưới 30 (thừa cân) và từ 30 (béo phì). BMI chỉ giúp sàng lọc.\n\n"
        "Để tính thử, hãy nhập **cao 1m70 nặng 65kg**.",
        "bmi", "weight"),
    "fat": cited(
        "**LDL và HDL** là hai loại hạt vận chuyển cholesterol.\n\n"
        "- **LDL** cao có thể khiến cholesterol tích tụ ở thành động mạch, tăng nguy cơ bệnh tim và đột quỵ.\n"
        "- **HDL** đưa cholesterol trở về gan.\n"
        "- **Triglyceride** là một loại chất béo khác trong máu, được cơ thể dùng làm năng lượng.\n\n"
        "CardioLab chỉ dùng ba mức cholesterol tổng quát, nên không suy ra được LDL hay HDL cụ thể.",
        "fat"),
    "sugar": cited(
        "**Đường huyết** là lượng glucose trong máu. Khi tăng kéo dài, đường huyết có thể làm tổn thương "
        "mạch máu và dây thần kinh điều khiển tim.\n\n"
        "Trong CardioLab, `gluc` có ba mã **1** (bình thường), **2** (cao), **3** (rất cao). "
        "Đây là mã dữ liệu. Muốn hiểu kết quả xét nghiệm cần biết đơn vị, loại xét nghiệm và thời điểm đo.",
        "sugar"),
    "a1c": cited(
        "**HbA1c** phản ánh đường huyết trung bình trong khoảng ba tháng gần đây. "
        "Đo đường huyết thông thường chỉ cho biết giá trị tại thời điểm lấy mẫu. "
        "Không thể quy trực tiếp HbA1c thành mã `gluc` trong đồ án.",
        "a1c"),
    "pulse": cited(
        "**Nhịp tim lúc nghỉ** của phần lớn người lớn khoảng **60–100 lần/phút**. Thuốc, căng thẳng "
        "và mức độ tập luyện có thể ảnh hưởng đến nhịp tim. Có thể đo vào buổi sáng trước khi ra khỏi giường. "
        "Nếu hồi hộp tái diễn hoặc kéo dài hơn vài phút, hãy đi khám.",
        "pulse", "beats"),
    "rhythm": cited(
        "**Rối loạn nhịp tim** xảy ra khi tín hiệu điện làm tim đập quá nhanh, quá chậm hoặc không đều. "
        "Cảm giác hồi hộp chưa đủ để xác định nguyên nhân. Nếu lặp lại hoặc kéo dài, nên đi khám. "
        "Nếu đang kèm đau ngực, khó thở hoặc sắp ngất, hãy gọi cấp cứu ngay.",
        "rhythm", "beats"),
    "diet": cited(
        "**Một cách ăn có lợi cho tim là DASH.** Bạn có thể bắt đầu từ bữa ăn hằng ngày.\n\n"
        "- Thêm rau, trái cây, ngũ cốc nguyên hạt, cá và các loại đậu.\n"
        "- Bớt nước chấm mặn, thịt nhiều mỡ, đồ ngọt và nước có đường.\n"
        "- Ví dụ một bữa gồm cơm gạo lứt, cá hấp, rau luộc và trái cây.",
        "diet"),
    "exercise": cited(
        "**Vận động ở người lớn** có thể chia thành nhiều buổi ngắn. Mốc tham khảo là ít nhất 150 phút "
        "vận động vừa mỗi tuần, ví dụ đi bộ nhanh 30 phút trong 5 ngày, cùng bài tập tăng sức mạnh ít nhất "
        "2 ngày mỗi tuần. Nếu có bệnh tim, hãy hỏi bác sĩ về mức tập phù hợp.",
        "exercise"),
    "smoke": cited(
        "**Hút thuốc** làm tăng huyết áp và nguy cơ nhồi máu cơ tim, đột quỵ. Bỏ thuốc có lợi cho sức khỏe. "
        "Trong dữ liệu, `smoke` chỉ ghi có hoặc không hút, không ghi số điếu mỗi ngày.",
        "habits"),
    "alcohol": cited(
        "**Uống nhiều rượu bia** có thể làm tăng huyết áp. Hạn chế rượu bia là một cách giảm nguy cơ. "
        "Trường `alco` trong đồ án chỉ có hai giá trị, không thể hiện lượng uống cụ thể.",
        "habits"),
    "meds": cited(
        "**Mình không thể chọn thuốc hoặc liều dùng qua chat.** Đừng tự bắt đầu, ngừng thuốc hay đổi liều. "
        "Hãy hỏi bác sĩ kê đơn hoặc dược sĩ, kèm tên thuốc, hàm lượng và các thuốc đang sử dụng.",
        "meds"),
    "model": (
        "**CardioLab phân loại hồ sơ theo nhãn `cardio`.** Từ 11 thông tin bạn nhập, ứng dụng tạo "
        "18 đặc trưng, gồm BMI và các chỉ số tính từ huyết áp. Mô hình trả về điểm cho nhãn 1.\n\n"
        "Từ **50%** trở lên, ứng dụng chọn nhãn 1 (có bệnh trong dữ liệu), dưới đó chọn nhãn 0. "
        "Ví dụ, 60% là điểm mô hình cho hồ sơ, không phải xác suất bị nhồi máu cơ tim trong 10 năm. "
        "Kết quả chỉ phục vụ học tập."
    ),
    "training": (
        "**Đồ án so sánh bốn thuật toán** gồm hồi quy logistic, Random Forest, XGBoost và mạng nơ-ron MLP. "
        "Mã huấn luyện dùng GridSearchCV để tìm tham số, sau đó lưu mô hình có AUC cao nhất trên tập kiểm tra. "
        "AUC phản ánh khả năng xếp hạng hai nhóm trên nhiều ngưỡng. Nó khác tỷ lệ dự báo đúng ở một ngưỡng cụ thể.\n\n"
        "Bạn có thể xem cách chọn mô hình trong `train_cardio_full.py` và cách dự báo trong `utils.py`."
    ),
}
