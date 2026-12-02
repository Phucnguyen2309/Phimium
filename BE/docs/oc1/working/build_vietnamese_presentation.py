from pathlib import Path
from docx import Document
from docx.shared import Pt

BASE = Path(__file__).resolve().parent
SOURCE = BASE.parent / 'Phimium_OC1_English_V4_Readiness_Table.docx'
OUT = BASE.parent / 'Phimium_OC1_Tieng_Viet_Doi_Chieu_V4.docx'
doc = Document(SOURCE)
assert len(doc.paragraphs) == 87

common = {
    'Slide content': 'Nội dung đưa lên slide',
    'Speaker notes': 'Lời trình bày gợi ý',
    'Evidence to show': 'Minh chứng cần trình chiếu',
}
paragraphs = {
    0: 'Nội dung thuyết trình OC1 Phimium',
    1: 'Bản tiếng Việt gồm ý cho slide và lời trình bày',
    2: 'Phimium đã triển khai các thành phần chính của MVP và thu thập phản hồi ban đầu từ ba người thử. Bước tiếp theo là chạy thử có kiểm soát, với điều kiện xác minh thanh toán, sửa lỗi UI và tiếp tục kiểm thử.',
    3: '1. Giới thiệu MVP và các chức năng cốt lõi',
    5: '• Tour và trải nghiệm địa phương tại TP.HCM dành cho người trẻ, sinh viên và người đi khám phá một mình.',
    6: '• Tìm tour, xem lịch trình, giá và ca khởi hành để lựa chọn phù hợp.',
    7: '• Đặt chỗ theo số khách, nhập điểm đón và giữ chỗ tạm thời.',
    8: '• Phân công Buddy và dùng AI Matchmaker để gợi ý theo sở thích, lịch và khả năng phục vụ.',
    9: '• Tích hợp SePay, theo dõi đơn, nhận email xác nhận và đánh giá tour/Buddy.',
    10: 'Giới hạn hiện tại: chưa có hoàn tiền tự động hoặc tự chia đơn lớn thành nhiều nhóm. AI gợi ý từ tour và Buddy có sẵn. Vẫn cần minh chứng demo thanh toán sandbox thực tế đã được xác nhận.',
    12: 'Phimium giúp người dùng tìm trải nghiệm địa phương và tham gia với sự hỗ trợ của Buddy. Nhóm tập trung vào người muốn biết rõ thông tin hoạt động và có người đồng hành. Buddy hỗ trợ người tham gia trong quá trình trải nghiệm.',
    13: 'MVP hiện tại cho phép người dùng duyệt tour, đọc lịch trình, chọn ca khởi hành và xem giá cho nhóm. Khách có thể nhập điểm đón, tạo đơn rồi chuyển sang trang thanh toán SePay. Hệ thống còn có trạng thái đơn, thông tin Buddy, email xác nhận và phản hồi cho tour/Buddy. AI Matchmaker bổ sung gợi ý theo sở thích và dữ liệu hiện có. Các chức năng đã được triển khai, còn demo toàn bộ luồng thanh toán vẫn cần xác minh.',
    15: 'Ảnh danh sách tour, chi tiết tour, biểu mẫu đặt chỗ, kết quả AI và trang theo dõi đơn. Địa chỉ web trong cấu hình dự án: https://phimiumsaigon.io.vn. Cần xác nhận truy cập và phiên bản đang chạy trước khi dùng làm demo trực tiếp.',
    16: '2. Quá trình phát triển MVP',
    19: 'Các mốc thời gian lấy từ lịch sử commit và nhật ký phát triển có ngày ghi nhận. Tên phiên bản mô tả từng giai đoạn phát triển.',
    21: 'Nhóm bắt đầu từ phần nền tảng gồm tài khoản, hoạt động và tham gia nhóm. Sau đó, nhóm bổ sung thanh toán và công cụ quản trị, rồi hoàn thiện thông tin chuyến đi và hỗ trợ điện thoại. Trong tháng 10, nhóm tích hợp AI Matchmaker và cải thiện cách đối chiếu yêu cầu của người dùng với thông tin tour thật.',
    22: 'Một quyết định quan trọng là tách tour khỏi từng ca khởi hành. Người dùng chọn ngày và giờ cụ thể. Hệ thống kiểm tra sức chứa, tính giá và giữ chỗ tạm thời. Với đơn có tiền, hệ thống chỉ hoàn tất xử lý booking sau khi nhận xác nhận thanh toán hợp lệ. Cách này giúp quản lý rõ hơn chỗ trống và trạng thái đơn.',
    24: 'Lịch sử commit, nhật ký phát triển AI và ảnh các màn hình cũ/mới tiêu biểu. Các thay đổi này chứng minh tiến độ phát triển; tác động đến mức độ dễ dùng vẫn cần kiểm thử trực tiếp.',
    25: '3. Trình diễn MVP hoạt động',
    27: '1. Tìm tour và mở trang chi tiết.',
    28: '2. Xem lịch trình, giá, các ca khởi hành và chỗ còn lại.',
    29: '3. Chọn ca và số khách, nhập điểm đón, chấp nhận điều khoản.',
    30: '4. Tạo đơn và hoàn tất thanh toán trong môi trường thử nghiệm SePay.',
    31: '5. Kiểm tra đơn đã xác nhận, các Buddy được phân công và email xác nhận.',
    32: 'Ví dụ AI: “Mình muốn trải nghiệm văn hóa và ghé uống cà phê tại TP.HCM. Mình đi một người và thích Buddy nói tiếng Việt, phong cách nhẹ nhàng.” Chọn một ngày tương lai có ca còn nhận khách.',
    33: 'Trạng thái demo: luồng đã có trong mã nguồn. Video toàn bộ quy trình sandbox thực tế vẫn cần được xác minh.',
    35: 'Kịch bản demo đi theo một đơn từ lúc tìm tour đến khi xác nhận. Nhóm bắt đầu với tour thật có ca sắp khởi hành, còn đủ chỗ và có Buddy khả dụng. Sau khi xem lịch trình, người dùng chọn ca, số khách, nhập điểm đón rồi tạo đơn.',
    36: 'Bước thanh toán sử dụng môi trường thử nghiệm. Hệ thống phải nhận và kiểm tra thông báo thanh toán trước khi xác nhận đã trả tiền. Chỉ quay về trang thành công chưa đủ chứng minh thanh toán thành công. Sau đó, nhóm đối chiếu thông tin đơn, Buddy và email xác nhận. Với AI, cần chiếu yêu cầu, kết quả gợi ý và lý do. Nhóm vẫn cần video toàn bộ luồng sandbox đã được xác minh trước khi trình bày đây là demo đã hoàn tất.',
    38: 'Link bản triển khai hoạt động, ảnh cùng một đơn qua từng bước và video demo liền mạch. Chuẩn bị video dự phòng lưu cục bộ. Nếu dùng thông báo thanh toán giả lập để kiểm tra kỹ thuật, phải ghi rõ là giả lập.',
    39: '4. Người dùng thử và kết quả',
    41: 'Ngày thử: 10/11/2026. Người tham gia: 3 người. Phương pháp: trực tiếp dùng website, kiểm thử thủ công và ghi nhận phản hồi định tính.',
    43: 'AI hỗ trợ rà soát mã và lập kế hoạch thử lại trong quá trình tổng hợp báo cáo. Vai trò này được ghi riêng, không cộng vào ba người thử.',
    44: 'Thông tin cần bổ sung: đặc điểm người tham gia, mức phù hợp với khách hàng mục tiêu, số nhiệm vụ hoàn thành, thời gian thao tác và số tình huống AI đã thử.',
    46: 'Ba người thử Phimium ngày 10/11/2026. Nguyễn Lê Phúc Nguyên dùng laptop để kiểm tra giao diện, bản dịch và AI Matchmaker. Nguyên phát hiện lỗi dịch và ghi nhận kết quả AI đúng yêu cầu trong tình huống đã thử. Bùi Minh Hải dùng điện thoại và phát hiện chữ đè lên nhau. Trần Thanh Tùng dùng laptop trải nghiệm website và nhận xét web chạy khá mượt.',
    47: 'Các phản hồi cung cấp thông tin ban đầu về giao diện và chức năng AI. Minh chứng hiện tại chưa ghi thời gian hoàn thành hoặc tỷ lệ hoàn thành nhiệm vụ. Nhóm cũng cần thêm thông tin trước khi khẳng định những người thử đại diện cho khách hàng mục tiêu. Kết quả AI tích cực chỉ áp dụng cho tình huống đã thử; nhận xét hiệu năng phản ánh trải nghiệm của một người.',
    49: 'Ảnh lỗi dịch và bố cục trên điện thoại, yêu cầu/kết quả AI của Phúc Nguyên và ghi chép phản hồi của Thanh Tùng. Bổ sung URL, trình duyệt, thông tin thiết bị và ghi chú gốc khi có.',
    50: '5. Đánh giá và cải tiến MVP',
    52: '• Các cải tiến AI đã triển khai giữ yêu cầu cụ thể và đối chiếu gợi ý với thông tin tour thật.',
    53: '• Đối chiếu tên địa điểm và kiểm tra ngữ nghĩa giúp giảm việc loại nhầm tour phù hợp.',
    54: '• Xác nhận thanh toán dựa trên thông báo SePay hợp lệ; có xử lý giao dịch lặp, tiền đến muộn và đơn hết hạn.',
    55: 'Cải tiến kỹ thuật đã triển khai và kiểm tra đã ghi nhận',
    57: 'Các kiểm tra giả lập thuộc nhiều đợt phát triển và có thể trùng phạm vi. Không cộng thành tổng số ca kiểm thử hoặc tính thành số người thử.',
    59: 'Nhóm đã thực hiện một số cải tiến kỹ thuật. Logic ghép giữ yêu cầu cụ thể, chấp nhận các tên địa điểm tương đương và kiểm chứng trải nghiệm dựa trên nội dung tour thật. Hệ thống có thể trả về không có kết quả khi thiếu căn cứ. Luồng thanh toán kiểm tra thông báo SePay, số tiền và trạng thái giao dịch thay vì dựa vào trang chuyển về.',
    60: 'Nhật ký phát triển ghi nhận các kiểm tra giả lập cho những thay đổi này. Chúng xác minh logic đã thử; hành vi AI thật, dữ liệu đang triển khai và toàn bộ luồng sandbox vẫn cần được kiểm chứng riêng.',
    62: 'Nhật ký phát triển ngày 26, 29 và 30/10/2026, cùng tài liệu tích hợp SePay. Chiếu đồng thời vấn đề, thay đổi đã làm và kết quả kiểm tra được ghi nhận. [S3, S7–S9]',
    63: 'Phản hồi người dùng và các việc cần cải thiện tiếp',
    64: '• Phản hồi tích cực: AI ghép đúng yêu cầu trong tình huống Phúc Nguyên đã thử.',
    65: '• Phản hồi tích cực: Thanh Tùng nhận xét website sử dụng khá mượt.',
    66: '• Vấn đề cần xử lý: lỗi dịch trên laptop và chữ đè lên nhau trên điện thoại.',
    69: 'Phản hồi cho thấy MVP đã đưa ra gợi ý AI hữu ích và trải nghiệm khá mượt trong các tình huống được báo cáo. Đồng thời, người thử cũng chỉ ra những lỗi UI cụ thể mà nhóm cần xử lý.',
    70: 'Với lỗi dịch, cần xác định đúng nội dung và ngôn ngữ đang chọn khi lỗi xuất hiện. Với giao diện điện thoại, cần tái hiện chữ chồng lấn ở đúng trang rồi điều chỉnh bố cục. Mã nguồn đã có thay đổi liên quan đến ngôn ngữ và điện thoại, nhưng vẫn cần đối chiếu với đúng lỗi được báo và xác nhận qua thử lại. Nhóm sẽ phân biệt cải tiến đã hoàn thành với việc dự định làm. Cũng cần đo thời gian phản hồi và thử thêm tình huống AI trước khi công bố hiệu năng hoặc độ chính xác trên phạm vi rộng.',
    72: 'Mỗi cải tiến cần nối vấn đề, phản hồi người thử, ảnh, thay đổi mã và kết quả thử lại. Ghi riêng ngày thử ban đầu với ngày thử lại sau này.',
    73: '6. Mức độ sẵn sàng phát triển kinh doanh',
    75: 'Đánh giá mức sẵn sàng: chạy thử có điều kiện và có kiểm soát.',
    78: 'Phimium có thể chạy thử quy mô nhỏ với điều kiện nhóm trực tiếp theo dõi. Các thành phần cốt lõi đã được triển khai và ba người thử đã cung cấp phản hồi ban đầu.',
    79: 'Trước khi thử bán có thu tiền, nhóm cần xác minh thanh toán và gửi email, chốt lịch tour/Buddy, sửa lỗi UI và có kênh hỗ trợ do người phụ trách tiếp nhận. Quy tắc hiện tại cần một Buddy cho mỗi khách. Tỷ lệ hoàn thành đặt chỗ/thanh toán, thời gian phản hồi và góp ý sau chuyến đi sẽ là căn cứ để mở rộng.',
    80: 'Lời kết',
    81: 'Bước tiếp theo là xác minh toàn bộ hành trình đặt tour, xử lý lỗi UI và chạy thử quy mô nhỏ với các tour và Buddy đã được xác nhận.',
    83: 'Video đã xác minh về đặt chỗ và thanh toán; lịch tour/Buddy đã chốt; kênh hỗ trợ hoạt động; kết quả thử lại lỗi UI và nhật ký kiểm thử đã cập nhật.',
    84: 'Nguồn tham chiếu',
    85: 'Báo cáo OC1 Phimium V3 và lịch sử commit. Phản hồi người dùng thử ngày 10/11/2026.',
    86: 'Nhật ký phát triển: [S3] Đăng ký và SePay; [S7] Thay đổi AI matching ngày 26/10; [S8] Ghép địa điểm ngày 29/10; [S9] Ghép ngữ nghĩa và lọc tag ngày 30/10/2026.',
}

tables = [
    [
        ['Thời gian', 'Phiên bản', 'Thay đổi chính', 'Lý do'],
        ['Tháng 6/2026', 'Nền tảng', 'Tài khoản, hoạt động, nhóm, đăng ký, check-in và phản hồi.', 'Xây dựng hành trình tham gia cơ bản.'],
        ['Tháng 9/2026', 'Giao dịch và vận hành', 'SePay, xác thực email, đăng nhập Google và công cụ quản trị.', 'Hỗ trợ đặt chỗ, thanh toán và quản lý hằng ngày.'],
        ['04/10/2026', 'Phối hợp chuyến đi', 'Nhiều Buddy, điểm đón và cập nhật giao diện điện thoại.', 'Giúp khách và Buddy chuẩn bị cho chuyến đi.'],
        ['14–15/10/2026', 'AI Matchmaker', 'Hồ sơ ghép Buddy, điểm dừng lịch trình và tích hợp AI.', 'Hỗ trợ lựa chọn theo nhu cầu cụ thể.'],
        ['26–30/10/2026', 'Cải tiến AI', 'Tên địa điểm tương đương, kiểm chứng dữ kiện, bộ lọc tốt hơn và lý do không có kết quả.', 'Giảm gợi ý không phù hợp và loại nhầm tour.'],
        ['05–08/11/2026', 'Tinh chỉnh AI và ngôn ngữ', 'Tiếp tục cải thiện AI và nội dung khi chuyển ngôn ngữ.', 'Cải thiện gợi ý và hiển thị song ngữ.'],
    ],
    [
        ['Người thử', 'Thiết bị', 'Nội dung kiểm tra', 'Kết quả'],
        ['Nguyễn Lê Phúc Nguyên', 'Laptop', 'UI, bản dịch và AI Matchmaker.', 'Phát hiện lỗi dịch. Ghi nhận AI ghép đúng yêu cầu trong tình huống đã thử.'],
        ['Bùi Minh Hải', 'Điện thoại', 'Giao diện web trên điện thoại.', 'Phát hiện chữ đè lên nhau, khiến nội dung khó đọc.'],
        ['Trần Thanh Tùng', 'Laptop', 'Trải nghiệm chung trên website.', 'Nhận xét website sử dụng khá mượt.'],
    ],
    [
        ['Vấn đề phát hiện', 'Bằng chứng', 'Cách sửa và trạng thái', 'Kết quả thử lại'],
        ['Yêu cầu trải nghiệm cụ thể bị thay bởi chủ đề quá rộng, có thể gợi ý sai tour.',
         'Nhật ký 26/10 ghi tình huống muốn món Hàn nhưng nhận tour món Hoa. [S7]',
         'Đã triển khai: giữ yêu cầu cụ thể, đối chiếu dữ kiện tour thật và cho phép không có kết quả.',
         'Nhật ký có kiểm tra kỹ thuật. Chưa có số đo tỷ lệ ghép đúng trên người dùng hoặc model thật.'],
        ['Tour bị loại vì địa chỉ TP.HCM không khớp “Ho Chi Minh City”.',
         'Tình huống lọc khu vực trong nhật ký 29/10. [S8]',
         'Đã triển khai: chuẩn hóa tên tương đương, đọc nội dung và lịch trình đúng tour.',
         'Nhật ký ghi 64 kiểm tra giả lập đạt. Chưa phải nghiệm thu với Gemini thật hoặc dữ liệu đang triển khai.'],
        ['Tour phù hợp bị loại do diễn đạt khác hoặc thiếu tag trùng.',
         'Nhật ký kiểm chứng ngữ nghĩa và lọc tag tour ngày 30/10. [S9]',
         'Đã triển khai: đánh giá ngữ nghĩa và trích dẫn nguồn; nới bộ lọc tag tour cho câu tự do có bằng chứng trải nghiệm hợp lệ.',
         'Nhật ký ghi 65 kiểm tra ngữ nghĩa và 62 kiểm tra bộ lọc đạt, dùng thành phần phụ thuộc và phản hồi HTTP giả lập.'],
        ['Trạng thái trang chuyển về từ cổng thanh toán chưa đủ xác nhận đã nhận tiền.',
         'Quy tắc và luồng tích hợp SePay hiện tại. [S3]',
         'Đã triển khai: kiểm tra thông báo SePay và số tiền; xử lý giao dịch lặp, tiền đến muộn và đơn hết hạn.',
         'Tài liệu ghi chưa thử sandbox thực tế. Cần quay toàn luồng và đối soát kết quả.'],
    ],
    [
        ['Vấn đề và bằng chứng', 'Cách xử lý', 'Trạng thái hiện tại', 'Việc cần thử lại'],
        ['Phúc Nguyên báo lỗi dịch khi dùng laptop.',
         'Xác định nội dung và trạng thái ngôn ngữ; sửa bản dịch hoặc logic cập nhật ngôn ngữ liên quan.',
         'Mã nguồn có thay đổi ngôn ngữ liên quan. Chưa xác nhận bản sửa đúng lỗi này.',
         'Mời Phúc Nguyên lặp lại thao tác và kiểm tra cả hai ngôn ngữ.'],
        ['Minh Hải báo chữ đè lên nhau trên điện thoại.',
         'Tái hiện màn hình; điều chỉnh xuống dòng, khoảng cách và bố cục theo kích thước màn hình.',
         'Đây là phương án dự định. Vẫn cần bản sửa và kết quả thử lại được xác nhận.',
         'Mời Minh Hải kiểm tra cùng trang và chụp kết quả sau sửa.'],
    ],
    [
        ['Điều kiện', 'Hiện trạng', 'Việc phải xác nhận trước khi thử bán'],
        ['Luồng đặt chỗ',
         'Đã có chọn ca, số khách, báo giá, điểm đón, tạo đơn và hết hạn giữ chỗ.',
         'Hoàn tất một đơn trên bản triển khai. Thử hết chỗ, thiếu dữ liệu, hủy và hết hạn.'],
        ['Thanh toán',
         'Có tích hợp SePay và nhận thông báo thanh toán. Chưa có minh chứng sandbox thực tế đã xác nhận.',
         'Xác minh số tiền và trạng thái đơn trong sandbox. Phân công người đối soát giao dịch cần kiểm tra.'],
        ['Lịch tour và Buddy',
         'Đã có ca khởi hành, chỗ trống, kiểm tra trùng lịch và phân công nhiều Buddy.',
         'Chốt lịch tour tương lai và Buddy khả dụng. Quy tắc hiện tại cần một Buddy cho mỗi khách.'],
        ['Xác nhận và hỗ trợ',
         'Có email xác nhận và cập nhật Buddy. Liên kết hỗ trợ/liên hệ ở chân trang vẫn dùng đường dẫn neo tạm.',
         'Xác nhận gửi email thành công. Công bố kênh có người phụ trách và cách xử lý hủy/đối soát thanh toán.'],
        ['Người dùng và chất lượng',
         'Ba người thử ngày 10/11/2026: AI đáp ứng yêu cầu của Phúc Nguyên; Thanh Tùng thấy web mượt. Còn lỗi dịch và chữ chồng lấn trên điện thoại.',
         'Sửa và thử lại hai lỗi UI, lưu minh chứng AI và thu phản hồi toàn hành trình từ khách mục tiêu.'],
        ['Dữ liệu và vận hành',
         'Tài liệu dự án nêu các cập nhật cấu trúc và dữ liệu cần có. Chưa xác nhận đã hoàn tất trên môi trường chạy.',
         'Kiểm tra cấu trúc dữ liệu, lịch trình, email và tích hợp. Xác minh cách khôi phục trước khi đón khách.'],
    ],
]

def replace_text(para, text):
    if para.runs:
        para.runs[0].text = text
        for run in para.runs[1:]:
            run.text = ''
    else:
        para.add_run(text)

for index, para in enumerate(doc.paragraphs):
    if not para.text:
        continue
    translated = common.get(para.text, paragraphs.get(index))
    if translated is None:
        raise ValueError(f'Untranslated paragraph: {index}')
    replace_text(para, translated)

assert len(doc.tables) == len(tables)
for table, rows in zip(doc.tables, tables):
    assert len(table.rows) == len(rows)
    for row, values in zip(table.rows, rows):
        assert len(row.cells) == len(values)
        for cell, text in zip(row.cells, values):
            replace_text(cell.paragraphs[0], text)
            for extra in cell.paragraphs[1:]:
                replace_text(extra, '')

doc.styles['Normal'].font.size = Pt(10.5)
doc.styles['Heading 1'].font.size = Pt(14.5)
doc.core_properties.title = 'Nội dung thuyết trình OC1 Phimium tiếng Việt'
doc.core_properties.subject = 'Bản tiếng Việt đối chiếu nội dung thuyết trình tiếng Anh V4'
doc.core_properties.author = 'Nhóm Phimium'
for section in doc.sections:
    for para in section.footer.paragraphs:
        for run in para.runs:
            run.text = run.text.replace('Phimium OC1 English', 'Phimium OC1 tiếng Việt')

doc.save(OUT)
print(OUT)
print('Translated paragraphs:', len([p for p in doc.paragraphs if p.text]))
print('Tables:', len(doc.tables))
