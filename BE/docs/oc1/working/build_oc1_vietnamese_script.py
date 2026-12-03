from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

BASE = Path(__file__).resolve().parent
SOURCE = BASE.parent / 'Phimium_OC1_English_Speaking_Script.docx'
OUT = BASE.parent / 'Phimium_OC1_Script_Thuyet_Trinh_Tieng_Viet.docx'
doc = Document(SOURCE)
for element in list(doc._element.body):
    if element.tag != qn('w:sectPr'):
        doc._element.body.remove(element)
doc.core_properties.title = 'Script thuyết trình OC1 Phimium tiếng Việt'
doc.core_properties.subject = 'Kịch bản nói liền mạch theo sáu mục rubric OC1'
doc.core_properties.author = 'Nhóm Phimium'
doc.styles['Normal'].font.size = Pt(11)

script = [
    ('Mở đầu', [
        'Em xin chào thầy cô và các bạn. Hôm nay, nhóm em xin trình bày về Phimium, nền tảng tour và trải nghiệm địa phương tại TP.HCM với sự hỗ trợ của Buddy. Bài trình bày gồm sáu phần: MVP hiện tại, quá trình phát triển, kịch bản demo, kết quả người dùng thử, các cải tiến và mức độ sẵn sàng kinh doanh.'
    ]),
    ('1. Giới thiệu MVP và các chức năng cốt lõi', [
        'Trước hết, Phimium hướng đến người trẻ, sinh viên và những người muốn tự khám phá nhưng vẫn cần người đồng hành. Sản phẩm giúp người dùng biết rõ mình sẽ tham gia hoạt động gì, vào thời gian nào và với chi phí bao nhiêu. Buddy là người hỗ trợ khách trong quá trình trải nghiệm.',
        'MVP hiện tại cho phép tìm tour, xem lịch trình, so sánh giá và chọn ca khởi hành còn chỗ. Khách có thể chọn số người, nhập điểm đón và tạo đơn. Hệ thống cũng đã tích hợp SePay, có trạng thái đơn, thông tin Buddy, email xác nhận và chức năng đánh giá.',
        'Ngoài ra, AI Matchmaker gợi ý dựa trên sở thích và dữ liệu tour, Buddy hiện có. Chức năng này hỗ trợ lựa chọn trong phạm vi sản phẩm đang cung cấp. Phiên bản hiện tại chưa hỗ trợ hoàn tiền tự động hoặc tự chia một đơn lớn thành nhiều nhóm.'
    ]),
    ('2. Quá trình phát triển MVP', [
        'Tiếp theo là quá trình phát triển. Trong tháng 6 năm 2026, nhóm xây dựng nền tảng gồm tài khoản, hoạt động, nhóm và đăng ký tham gia. Sang tháng 9, nhóm bổ sung thanh toán, xác thực email, đăng nhập Google và công cụ quản trị.',
        'Trong tháng 10, nhóm hoàn thiện việc phối hợp chuyến đi bằng thông tin điểm đón, phân công nhiều Buddy và cập nhật giao diện điện thoại. Nhóm cũng tích hợp AI Matchmaker. Các thay đổi sau đó tập trung vào ghép địa điểm, kiểm chứng trải nghiệm và hiển thị song ngữ.',
        'Một quyết định quan trọng là tách tour khỏi từng ca khởi hành. Người dùng chọn ngày và giờ cụ thể; hệ thống kiểm tra sức chứa, tính giá và giữ chỗ tạm thời. Với đơn có tiền, hệ thống chỉ hoàn tất xử lý booking sau khi nhận xác nhận thanh toán hợp lệ. Cách này giúp quản lý rõ hơn chỗ trống và trạng thái đơn.'
    ]),
    ('3. Trình diễn MVP hoạt động', [
        'Ở phần demo, nhóm em sẽ đi theo một đơn từ tìm tour đến xác nhận. Đầu tiên, khách tìm tour, mở trang chi tiết và xem lịch trình, giá cùng các ca còn chỗ. Sau đó, khách chọn ca, số người, nhập điểm đón và chấp nhận điều khoản.',
        'Sau khi tạo đơn, khách chuyển sang môi trường thử nghiệm SePay. Hệ thống phải nhận và kiểm tra thông báo thanh toán trước khi xác nhận đã trả tiền. Tiếp theo, nhóm đối chiếu đơn, các Buddy được phân công và email xác nhận.',
        'Với AI Matchmaker, một yêu cầu minh họa là: “Mình muốn trải nghiệm văn hóa và ghé uống cà phê tại TP.HCM. Mình đi một người, thích Buddy nói tiếng Việt và phong cách nhẹ nhàng.” Nhóm sẽ trình bày yêu cầu, kết quả gợi ý và phần giải thích.',
        'Luồng này đã được triển khai trong mã nguồn. Tuy nhiên, nhóm vẫn cần video toàn bộ quy trình sandbox thực tế đã được xác minh trước khi báo cáo demo thanh toán là hoàn tất.'
    ]),
    ('4. Người dùng thử và kết quả', [
        'Nhóm đã thu thập phản hồi thông qua kiểm thử thủ công với ba người vào ngày 10 tháng 11 năm 2026.',
        'Người thứ nhất là Nguyễn Lê Phúc Nguyên, sử dụng laptop để kiểm tra giao diện, bản dịch và AI Matchmaker. Nguyên phát hiện lỗi dịch trên giao diện. Riêng tình huống AI đã thử, Nguyên ghi nhận kết quả ghép đúng yêu cầu.',
        'Người thứ hai là Bùi Minh Hải, sử dụng điện thoại để kiểm tra giao diện web. Hải phát hiện chữ bị đè lên nhau, khiến một số nội dung khó đọc.',
        'Người thứ ba là Trần Thanh Tùng, sử dụng laptop trải nghiệm website. Tùng nhận xét web sử dụng khá mượt.',
        'Các kết quả này cung cấp phản hồi ban đầu về UI và chức năng AI. Nhóm vẫn cần thử rộng hơn với khách hàng mục tiêu, ghi số nhiệm vụ hoàn thành và thời gian thao tác. Kết quả AI tích cực chỉ áp dụng cho tình huống Nguyên đã thử; nhận xét hiệu năng phản ánh trải nghiệm của Tùng. Trong quá trình tổng hợp báo cáo, AI còn hỗ trợ rà soát mã và lập kế hoạch thử lại. Vai trò này được ghi riêng, không tính vào ba người thử.'
    ]),
    ('5. Đánh giá và cải tiến MVP', [
        'Về cải tiến, nhật ký phát triển ghi nhận bốn nhóm thay đổi kỹ thuật.',
        'Thứ nhất, yêu cầu cụ thể từng bị hiểu thành chủ đề quá rộng. Ví dụ, khách muốn món Hàn nhưng nhận gợi ý tour món Hoa. Nhóm đã sửa logic để giữ yêu cầu cụ thể, đối chiếu dữ kiện tour thật và cho phép trả về không có kết quả khi thiếu căn cứ.',
        'Thứ hai, cách ghi địa điểm có thể khiến tour phù hợp bị loại. Chẳng hạn, địa chỉ ghi TP.HCM không khớp với tên Ho Chi Minh City. Nhóm đã bổ sung các tên tương đương, đồng thời kiểm tra nội dung tour và lịch trình.',
        'Thứ ba, tour phù hợp có thể bị loại do diễn đạt khác hoặc không trùng tag. Nhóm bổ sung đánh giá ngữ nghĩa và trích dẫn nguồn. Với câu nhập tự do, hệ thống có thể dùng bằng chứng trải nghiệm đã kiểm chứng thay vì bắt buộc tour phải có tag trùng.',
        'Thứ tư, chỉ quay về trang thanh toán thành công chưa đủ chứng minh đã nhận tiền. Logic đã triển khai kiểm tra thông báo SePay, số tiền, giao dịch lặp, tiền đến muộn và đơn hết hạn.',
        'Nhóm đã kiểm tra các logic ghép địa điểm, xử lý kết quả AI và lọc tour bằng dữ liệu giả lập. Ngoài ra, Phúc Nguyên đã thử chức năng AI trên website và ghi nhận kết quả đúng yêu cầu trong tình huống đã thử. Nhóm cần tiếp tục thử thêm các tình huống và xác minh toàn bộ luồng thanh toán sandbox.',
        'Với lỗi dịch và giao diện điện thoại do người thử báo, nhóm vẫn cần xác nhận bản sửa và kết quả thử lại. Mã nguồn có thay đổi liên quan, nhưng chưa đủ căn cứ nói chúng đã xử lý đúng hai lỗi này. Nhóm cần tái hiện lỗi, chỉnh đúng phần liên quan rồi mời người thử lặp lại thao tác. Báo cáo sẽ phân biệt rõ việc đã hoàn thành với việc dự định làm.'
    ]),
    ('6. Mức độ sẵn sàng phát triển kinh doanh', [
        'Cuối cùng, nhóm đánh giá Phimium ở mức chạy thử có điều kiện, quy mô nhỏ và có người theo dõi trực tiếp.',
        'Trước khi thử bán có thu tiền, nhóm cần xác minh toàn bộ luồng đặt chỗ, thanh toán và email; chốt lịch tour cùng Buddy khả dụng; xử lý lỗi UI đã ghi nhận. Đồng thời, cần có kênh hỗ trợ do người phụ trách tiếp nhận, quy trình đối soát thanh toán và kiểm tra dữ liệu cũng như cách khôi phục trên môi trường chạy.',
        'Quy tắc phân công hiện tại cần một Buddy cho mỗi khách, nên quy mô chạy thử phải phù hợp nguồn lực thực tế. Sau đó, nhóm sẽ đo tỷ lệ hoàn thành đặt chỗ và thanh toán, thời gian phản hồi cùng góp ý sau chuyến đi để quyết định khi nào mở rộng.'
    ]),
    ('Lời kết', [
        'Phimium đã triển khai các thành phần chính của MVP và nhận phản hồi ban đầu từ ba người thử. Bước tiếp theo là xác minh toàn bộ hành trình, xử lý lỗi UI và chạy thử quy mô nhỏ với tour, Buddy đã được xác nhận. Nhóm em xin cảm ơn thầy cô và các bạn đã lắng nghe.'
    ]),
]

doc.add_paragraph('Script thuyết trình OC1 Phimium', 'Title')
doc.add_paragraph('Bản tiếng Việt để tập nói theo sáu mục rubric', 'Subtitle')
intro = doc.add_paragraph('Đọc liền mạch theo các đoạn dưới đây. Các tiêu đề dùng để theo dõi slide, không cần đọc thành tiếng. Thời lượng phụ thuộc tốc độ nói và thời gian thao tác demo.')
for run in intro.runs:
    run.font.size = Pt(9.5)
for title, paragraphs in script:
    doc.add_paragraph(title, 'Heading 2' if title in ['Mở đầu', 'Lời kết'] else 'Heading 1')
    for paragraph in paragraphs:
        doc.add_paragraph(paragraph)
for section in doc.sections:
    for paragraph in section.footer.paragraphs:
        for run in paragraph.runs:
            run.text = run.text.replace('Phimium OC1 Script', 'Phimium OC1 tiếng Việt')
doc.save(OUT)
print(OUT)
print('Rubric sections:', len([p for p in doc.paragraphs if p.style.name == 'Heading 1']))
