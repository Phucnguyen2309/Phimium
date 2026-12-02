from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / 'Phimium_OC1_V3_Ba_nguoi_thu_10-11.docx'
doc = Document()
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.top_margin = Cm(1.8)
section.bottom_margin = Cm(1.7)
section.left_margin = Cm(1.9)
section.right_margin = Cm(1.9)
section.footer_distance = Cm(.8)

for name in ['Normal', 'Title', 'Subtitle', 'Heading 1', 'Heading 2', 'Heading 3', 'Caption']:
    style = doc.styles[name]
    style.font.name = 'Arial'
    style.font.color.rgb = RGBColor(0, 0, 0)
    style._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Arial')
    style.paragraph_format.space_after = Pt(6)
normal = doc.styles['Normal']
normal.font.size = Pt(10.5)
normal.paragraph_format.line_spacing = 1.12
normal.paragraph_format.widow_control = True
doc.styles['Title'].font.size = Pt(25)
doc.styles['Title'].font.bold = True
doc.styles['Subtitle'].font.size = Pt(11)
for name, size in [('Heading 1', 14), ('Heading 2', 11.5), ('Heading 3', 10.5)]:
    st = doc.styles[name]
    st.font.size = Pt(size)
    st.font.bold = True
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.space_before = Pt(10)
    st.paragraph_format.space_after = Pt(6)
doc.styles['Caption'].font.size = Pt(9)
doc.styles['Caption'].font.italic = False
doc.core_properties.title = 'Báo cáo OC1 Phimium'
doc.core_properties.subject = 'MVP, quá trình phát triển, demo, người dùng thử, cải tiến và mức độ sẵn sàng'
doc.core_properties.author = 'Nhóm Phimium'
doc.core_properties.keywords = 'Phimium, OC1, MVP'

def p(text='', bold=False, style=None, size=None, after=None):
    para = doc.add_paragraph(style=style)
    run = para.add_run(text)
    run.bold = bold
    if size:
        run.font.size = Pt(size)
    if after is not None:
        para.paragraph_format.space_after = Pt(after)
    return para

def sub(text):
    return doc.add_paragraph(text, 'Heading 2')

def page_heading(text):
    para = doc.add_paragraph(text, 'Heading 1')
    para.paragraph_format.space_before = Pt(16)
    return para

def bullet(text):
    para = p('• ' + text)
    para.paragraph_format.left_indent = Cm(.25)
    para.paragraph_format.first_line_indent = Cm(-.25)
    return para

def note(text):
    return p(text, size=9, after=7)

def table(headers, rows, widths, size=9.2):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for column, width in zip(t.columns, widths):
        column.width = Cm(width)
    tblpr = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '5')
        el.set(qn('w:color'), 'D9D9D9')
        borders.append(el)
    tblpr.append(borders)
    margins = OxmlElement('w:tblCellMar')
    for edge, val in [('top', '85'), ('left', '105'), ('bottom', '85'), ('right', '105')]:
        el = OxmlElement('w:' + edge)
        el.set(qn('w:w'), val)
        el.set(qn('w:type'), 'dxa')
        margins.append(el)
    tblpr.append(margins)
    repeat = OxmlElement('w:tblHeader')
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for i, text in enumerate(headers):
        t.rows[0].cells[i].text = text
    for values in rows:
        cells = t.add_row().cells
        for i, text in enumerate(values):
            cells[i].text = text
    for ri, row in enumerate(t.rows):
        # Let long tables continue on a new page while keeping individual records intact.
        cant_split = OxmlElement('w:cantSplit')
        row._tr.get_or_add_trPr().append(cant_split)
        for ci, cell in enumerate(row.cells):
            cell.width = Cm(widths[ci])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            shading = OxmlElement('w:shd')
            shading.set(qn('w:fill'), 'E7EDF3' if ri == 0 else ('F7F9FB' if ri % 2 == 0 else 'FFFFFF'))
            cell._tc.get_or_add_tcPr().append(shading)
            for para in cell.paragraphs:
                para.paragraph_format.space_after = Pt(1)
                para.paragraph_format.line_spacing = 1.05
                if ci == 0 and widths[ci] < 2.1:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in para.runs:
                    run.font.name = 'Arial'
                    run.font.size = Pt(size)
                    run.font.color.rgb = RGBColor(0, 0, 0)
                    run.bold = ri == 0
    p('', after=1).paragraph_format.line_spacing = .25
    return t

def link(label, url):
    para = doc.add_paragraph()
    h = OxmlElement('w:hyperlink')
    rel = para.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    h.set(qn('r:id'), rel)
    r = OxmlElement('w:r')
    rp = OxmlElement('w:rPr')
    color = OxmlElement('w:color'); color.set(qn('w:val'), '124C7B'); rp.append(color)
    r.append(rp)
    tx = OxmlElement('w:t'); tx.text = label; r.append(tx)
    h.append(r); para._p.append(h)
    return para

# Code-drawn process diagram, not a screenshot of the product.
image = Image.new('RGB', (1720, 495), 'white')
draw = ImageDraw.Draw(image)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 25)
font_b = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 27)
xs = [18, 452, 886, 1320]
top_labels = [('01', 'Tìm tour hoặc\nnhập sở thích'), ('02', 'Xem lịch trình\nvà giá tour'), ('03', 'Chọn ca, số khách\nvà điểm đón'), ('04', 'Tạo đơn và\ngiữ chỗ')]
bottom_labels = [('08', 'Xem nhóm, Buddy\nvà email xác nhận'), ('07', 'Xác nhận đơn\nvà phân công Buddy'), ('06', 'Hệ thống nhận\nxác nhận thanh toán'), ('05', 'Thanh toán\ntrong sandbox')]
for y, labels in [(25, top_labels), (285, bottom_labels)]:
    for x, (num, label) in zip(xs, labels):
        draw.rounded_rectangle((x, y, x+380, y+150), radius=15, fill='#F5F7FA', outline='#9BAABA', width=2)
        draw.text((x+17, y+14), num, font=font_b, fill='#22394D')
        draw.multiline_text((x+17, y+58), label, font=font, fill='black', spacing=8)
def arrow(a, b):
    draw.line([a,b], fill='#45647C', width=4)
    x,y=b; ax,ay=a
    if y == ay:
        sign = 1 if x > ax else -1
        draw.polygon([(x,y),(x-sign*13,y-8),(x-sign*13,y+8)], fill='#45647C')
    else:
        draw.polygon([(x,y),(x-8,y-13),(x+8,y-13)], fill='#45647C')
for k in range(3):
    arrow((xs[k]+385,100),(xs[k+1]-8,100))
    arrow((xs[k+1]-8,360),(xs[k]+385,360))
arrow((1510,183),(1510,276))
draw.text((18,460), 'Luồng thiết kế hiện tại cần được quay lại bằng thao tác trên bản triển khai thực tế.', font=font, fill='#465666')
flow_path = BASE/'luong_su_dung.png'
image.save(flow_path)

p('Báo cáo OC1 Phimium', style='Title')
p('MVP hiện tại và mức độ sẵn sàng chạy thử', style='Subtitle')
note('Ngày cập nhật 03/12/2026')
p('Phimium đã có mã nguồn cho hành trình tìm tour, xem lịch và giá, đặt chỗ, thanh toán qua SePay, phân công Buddy và gửi đánh giá. Nhóm cũng đã bổ sung AI Matchmaker để gợi ý tour và Buddy theo nhu cầu. Mức phù hợp để triển khai tiếp là chạy thử có điều kiện: cần xác nhận luồng thanh toán thực tế, dữ liệu vận hành và kết quả người dùng thử trước khi mở rộng.')
p('Ngày 10/11/2026, ba người đã trực tiếp dùng thử Phimium: Nguyễn Lê Phúc Nguyên dùng laptop, phát hiện lỗi dịch và ghi nhận AI Matchmaker ghép đúng yêu cầu trong tình huống đã thử; Bùi Minh Hải phát hiện chữ đè lên nhau trên điện thoại; Trần Thanh Tùng nhận xét website sử dụng khá mượt. Mục 4 trình bày manual testing và vai trò AI hỗ trợ rà soát. Các vị trí [CẦN BỔ SUNG] cần được hoàn thiện bằng minh chứng thực tế trước khi nộp.', size=10)

doc.add_paragraph('1. MVP Overview & Core Features — Giới thiệu MVP hiện tại', 'Heading 1')
sub('Đối tượng và vấn đề cần giải quyết')
p('Phimium hướng đến người trẻ, sinh viên và người muốn tham gia trải nghiệm địa phương nhưng gặp khó khi tự tìm hoạt động phù hợp hoặc đi cùng người lạ. Với định hướng tour và trải nghiệm tại TP.HCM hiện nay, sản phẩm tập trung vào hai nhu cầu: biết rõ mình sẽ tham gia hoạt động gì, vào lúc nào, với chi phí bao nhiêu; và có Buddy đồng hành để hỗ trợ trong chuyến đi. Đây là nhóm khách mục tiêu cần được đối chiếu với thành phần người đã dùng thử. [S1]')
sub('Chức năng đã có trong phiên bản hiện tại')
table(['Chức năng', 'Phần đã triển khai', 'Lợi ích cho người dùng'], [
    ['Tìm tour', 'Danh sách tour; tìm từ khóa; lọc loại, khu vực, thời lượng, ngày và quy mô nhóm.', 'Thu hẹp lựa chọn theo nhu cầu và thời gian có thể tham gia.'],
    ['Xem lịch trình và giá', 'Chi tiết tour, điểm dừng, thời gian; ca khởi hành và chỗ trống; báo giá theo người lớn, trẻ em và mã giảm giá.', 'Hiểu nội dung chuyến đi và tổng chi phí trước khi đặt.'],
    ['Đặt chỗ', 'Chọn ca và số khách; nhập điểm đón; chấp nhận điều khoản; tạo đơn, giữ chỗ và hủy đơn chưa thanh toán theo quy tắc.', 'Đặt đúng lịch, cung cấp điểm đón và theo dõi hạn thanh toán.'],
    ['Ghép Buddy và AI', 'Gợi ý tour/Buddy từ sở thích hoặc câu mô tả; lọc lịch, ngôn ngữ, phong cách và điều kiện tour; lưu lựa chọn để kiểm tra lại khi đặt.', 'Có đề xuất phù hợp hơn và biết lý do khi chưa tìm được lựa chọn.'],
    ['Thanh toán', 'Tạo phiên SePay, chuyển sang trang thanh toán; nhận và kiểm tra thông báo kết quả từ nhà cung cấp; xử lý đơn hết hạn.', 'Đơn chỉ được xác nhận tiền theo dữ liệu hệ thống nhận và kiểm tra.'],
    ['Theo dõi chuyến đi', 'Xem đơn, nhóm và Buddy; check-in; email xác nhận và email cập nhật Buddy có cơ chế gửi lại khi lỗi.', 'Có thông tin tập trung để chuẩn bị và liên hệ cho chuyến đi.'],
    ['Đánh giá', 'Gửi điểm và nhận xét riêng cho tour, Buddy; lưu đánh giá và cập nhật điểm trung bình Buddy.', 'Góp ý trải nghiệm và cung cấp dữ liệu để nhóm cải thiện dịch vụ.'],
], [3.0, 8.0, 6.2])
note('Căn cứ chức năng: mã giao diện, API và logic nghiệp vụ hiện có. Có mã nguồn chưa đồng nghĩa mọi chức năng đã được nghiệm thu trên website. [S2–S5]')
sub('Phạm vi hiện tại và phần chưa hỗ trợ')
p('MVP có đăng ký tài khoản, xác thực email, đăng nhập và giao diện riêng cho khách, Buddy, quản trị viên. Quản trị viên có công cụ quản lý tour, ca khởi hành, đơn, Buddy, thanh toán và đánh giá. Với booking thường, hệ thống chọn Buddy đang hoạt động, không trùng lịch và xếp theo điểm đánh giá; với booking từ AI, hệ thống kiểm tra lại đội Buddy của đề xuất. Nghiệp vụ hiện tại cần số Buddy bằng tổng số khách trong đơn, nên khả năng phục vụ phụ thuộc trực tiếp vào lịch và số Buddy sẵn có. [S2–S4]')
p('Chưa có hoàn tiền tự động cho đơn đã trả tiền; giao dịch cần đối soát phải do nhóm vận hành xử lý. Chưa có cơ chế tự chia đơn lớn vượt giới hạn nhóm thành nhiều nhóm. AI chỉ đề xuất từ tour, lịch trình và Buddy có dữ liệu, không tự tạo một tour mới. Nhập câu tự do cần Gemini được cấu hình; tìm bằng các trường có cấu trúc có thể dùng bộ ghép theo tag. Chưa có minh chứng tích hợp thanh toán sandbox thực tế, kiểm thử tải hoặc kênh hỗ trợ hoạt động từ liên kết ở chân trang. [S3–S5]')
sub('Minh chứng cho mục 1')
link('Địa chỉ web trong cấu hình triển khai: https://phimiumsaigon.io.vn', 'https://phimiumsaigon.io.vn')
note('Địa chỉ trên xuất hiện trong cấu hình dự án; cần xác nhận truy cập và phiên bản đang chạy trước khi sử dụng làm link demo. [S5]')
p('[CẦN BỔ SUNG MC01] Ảnh danh sách tour, chi tiết lịch trình, khung chọn ca và số khách, kết quả AI, đơn và Buddy, màn hình đánh giá. Mỗi ảnh cần có chú thích chức năng và ngày chụp. Sơ đồ luồng sử dụng nằm ở mục 3.', size=10)

page_heading('2. MVP Development Process — Quá trình từ prototype đến MVP')
p('Bản đầu của Phimium tập trung vào tài khoản, hoạt động, Buddy và việc tham gia nhóm. Các giai đoạn sau bổ sung thanh toán, quản trị, thông tin chuyến đi và AI Matchmaker. Bảng dưới dùng ngày commit hoặc ngày ghi trong nhật ký phát triển; tên phiên bản là tên mô tả giai đoạn, không phải số bản phát hành chính thức. [S1, S6]')
table(['Thời gian', 'Phiên bản', 'Thay đổi', 'Lý do'], [
    ['15–20/06/2026', 'Bản nền tảng', 'Tạo cấu trúc; đăng nhập/đăng ký, hoạt động, Buddy; tham gia nhóm; check-in và phản hồi. Commit 9862285, 89d5240, 0af0bd6, c35b4da.', 'Thiết lập hành trình tài khoản → tìm hoạt động → tham gia → phản hồi.'],
    ['11–27/09/2026', 'Bổ sung giao dịch', 'Tích hợp SePay; xác thực email OTP; đăng nhập Google; mở rộng API quản trị. Commit a32baca, c4b8d93, 4d08793, 28e53b6.', 'Bổ sung các bước cần có khi khách tạo đơn và thực hiện thanh toán.'],
    ['30/09/2026', 'Quản lý vận hành', 'Giao diện quản trị, đồng bộ trạng thái khách/Buddy, sửa sức chứa ca và báo cáo doanh thu. Commit 007e159, 63665ec.', 'Giúp nhóm quản lý lịch, chỗ trống và dữ liệu đặt tour nhất quán hơn.'],
    ['04/10/2026', 'Hoàn thiện chuyến đi', 'Nhiều Buddy trong một đơn; điểm đón; check-in; cổng Buddy, bản đồ và giao diện điện thoại. Commit f0cb772, 48fd31d, 98b9765.', 'Bổ sung thông tin để khách và Buddy phối hợp trước và trong chuyến đi.'],
    ['14–15/10/2026', 'AI Matchmaker', 'Hồ sơ ghép Buddy; lịch trình nhiều điểm; tích hợp gợi ý AI và dashboard. Commit 0aae796, d0f20ba, 44e36b8.', 'Chuyển từ tự duyệt danh sách sang hỗ trợ lựa chọn theo nhu cầu cụ thể.'],
    ['26–30/10/2026', 'Cải thiện kết quả AI', 'Giữ yêu cầu cụ thể; cho phép không có kết quả; chuẩn hóa địa danh; kiểm chứng trích dẫn; sửa lọc tag tour. Nhật ký [S7–S9].', 'Sửa các tình huống ghép sai nhu cầu hoặc loại nhầm tour phù hợp vì cách ghi địa điểm và tag.'],
    ['05–08/11/2026', 'Tinh chỉnh AI và ngôn ngữ', 'Có commit cải thiện AI và sửa đổi ngôn ngữ. Commit 9a8c612, f6ce6bb.', 'Hoàn thiện tương tác AI và hiển thị song ngữ; cần demo để xác nhận hiệu quả thực tế.'],
], [2.1, 2.8, 8.0, 4.3], size=9)
sub('Quyết định quan trọng trong luồng đặt tour')
p('Luồng hiện tại tách tour khỏi từng ca khởi hành. Khách chọn ca cụ thể và số người; hệ thống tính lại giá, giữ chỗ và tạo đơn chờ thanh toán. Booking có tiền được xác nhận sau thông báo SePay hợp lệ, rồi mới hoàn tất phân nhóm và phân công Buddy. Với lựa chọn AI, Buddy được giữ theo đề xuất khi tạo đơn và kiểm tra lại khi xác nhận. Khi hết hạn, hệ thống giải phóng chỗ và các tài nguyên đã giữ. Cách tổ chức này giúp tránh việc coi đơn chưa thanh toán là đơn đã hoàn tất. [S3, S4]')
note('Lý do trong bảng diễn giải mục đích kỹ thuật của thay đổi; chưa phải kết luận rút ra từ khảo sát người dùng nếu không có biên bản thử nghiệm kèm theo.')
p('[CẦN BỔ SUNG MC02] Chèn ảnh giao diện cũ/mới hoặc link Figma có quyền xem; chọn 2–3 thay đổi tiêu biểu để so sánh. Minh chứng sẵn có là lịch sử commit và nhật ký ngày 26–30/10. Chưa gán ngày phát hành cho các thay đổi chỉ được ghi nhận ở mã nguồn hiện tại.', size=10)

page_heading('3. MVP Demonstration — Chứng minh sản phẩm chạy được')
p('Kịch bản demo đi theo một khách đặt tour có Buddy. Trước buổi trình bày, nhóm cần chuẩn bị tài khoản khách đã xác thực, một tour có lịch trình và ca tương lai còn chỗ, đủ Buddy đúng lịch, môi trường SePay thử nghiệm và hộp thư nhận xác nhận. Không dùng giao dịch tiền thật cho kịch bản sandbox.')
doc.add_picture(str(flow_path), width=Cm(17.2))
p('Hình 1. Luồng sử dụng theo thiết kế hiện tại. Đây là sơ đồ quy trình, không thay thế ảnh hoặc video thao tác sản phẩm.', style='Caption')
table(['Bước', 'Thao tác thực tế', 'Kết quả cần quay hoặc chụp'], [
    ['1', 'Mở danh sách, nhập từ khóa hoặc chọn bộ lọc và mở một tour.', 'Danh sách có dữ liệu và tour đã chọn xuất hiện đúng điều kiện.'],
    ['2', 'Xem điểm dừng, ngày/giờ, chỗ trống và giá.', 'Trang chi tiết có lịch trình, ca còn nhận khách và giá hiển thị.'],
    ['3', 'Chọn một ca, 1 người lớn, 0 trẻ em; nhập điểm đón; xác nhận điều khoản.', 'Tổng tiền và thông tin ca được cập nhật; có thông báo khi dữ liệu thiếu.'],
    ['4', 'Tạo đơn và tiếp tục thanh toán.', 'Có mã đơn, trạng thái chờ thanh toán, hạn giữ chỗ và trang SePay sandbox.'],
    ['5', 'Hoàn tất thanh toán thử; quay lại hệ thống.', 'Thông báo từ SePay được tiếp nhận, trạng thái thanh toán trên hệ thống được cập nhật.'],
    ['6', 'Mở dashboard, chi tiết nhóm và email.', 'Cùng mã đơn, ca, số khách và Buddy; email có thông tin chuyến đi. Nếu thiếu Buddy phải hiện trạng thái đang sắp xếp.'],
], [1.4, 7.4, 8.4])
sub('Tình huống AI cần trình bày')
p('Khách nhập: “Mình muốn khám phá văn hóa và uống cà phê tại TP.HCM, đi một người, thích Buddy nói tiếng Việt và phong cách nhẹ nhàng”, kèm ngày tương lai có ca thật. Nhóm quay lại tiêu chí AI hiểu, kết quả tour/Buddy, lý do đề xuất và bước mở tour để đặt. Khi thanh toán xong, đối chiếu đội Buddy với lựa chọn ban đầu. Nếu không có tour đáp ứng, hệ thống phải giải thích chưa tìm được kết quả; không sửa dữ liệu hoặc thay câu hỏi rồi trình bày như kết quả của yêu cầu gốc. [S4]')
sub('Tiêu chí nghiệm thu và minh chứng demo')
p('Demo chỉ được ghi là thành công khi cùng một đơn đi hết hành trình từ tạo booking đến xác nhận thanh toán, xem đơn/Buddy và nhận email. Không xem trang chuyển về “success” là bằng chứng duy nhất đã trả tiền. Tài liệu tích hợp hiện ghi chưa thử SePay sandbox thật; vì vậy phần này là kịch bản cần thực hiện và ghi hình, chưa phải kết quả chạy thử đã được xác nhận. [S3]')
p('[CẦN BỔ SUNG MC03] Link demo đã kiểm tra; video toàn luồng có ngày quay; ảnh mã đơn và kết quả; video AI với dữ liệu thật. Lưu một bản video chạy cục bộ để dùng khi mạng hoặc dịch vụ ngoài gián đoạn. Nếu dùng thông báo thanh toán giả lập để kiểm tra kỹ thuật, ghi rõ “giả lập”, tách khỏi video sandbox.', size=10)

page_heading('4. User Testing & Validation — Người dùng thử và kết quả')
p('Ngày 10/11/2026, Phimium được ba người trực tiếp dùng thử: Nguyễn Lê Phúc Nguyên, Bùi Minh Hải và Trần Thanh Tùng. Phúc Nguyên dùng laptop để kiểm tra UI, nội dung dịch và AI Matchmaker; Minh Hải kiểm tra giao diện trên điện thoại; Thanh Tùng dùng thử website và nhận xét hiệu năng khá mượt. Kết quả ghi nhận cả điểm hoạt động tốt và vấn đề cần cải thiện. [S11]')
sub('Ai đã dùng thử và thử như thế nào')
table(['Thông tin kiểm thử', 'Dữ liệu đã ghi nhận'], [
    ['Thời điểm và quy mô', 'Cả 3 người dùng thử ngày 10/11/2026. [CẦN BỔ SUNG] Số lượt thử và thời lượng thao tác của từng người.'],
    ['Đặc điểm người tham gia', 'Nguyễn Lê Phúc Nguyên, Bùi Minh Hải và Trần Thanh Tùng. Chưa có thông tin tuổi, nghề nghiệp hoặc quan hệ với nhóm; chưa xác nhận mức đại diện cho khách hàng mục tiêu.'],
    ['Bản sản phẩm và thiết bị', 'Website Phimium. Phúc Nguyên dùng laptop; Minh Hải dùng điện thoại; chưa ghi nhận thiết bị của Thanh Tùng. [CẦN BỔ SUNG] URL/phiên bản, trình duyệt, hệ điều hành và ngôn ngữ khi thử.'],
    ['Nhiệm vụ và phương pháp', 'Manual testing: trực tiếp sử dụng website và ghi nhận phản hồi. Phúc Nguyên kiểm tra UI, bản dịch và AI Matchmaker; Minh Hải kiểm tra UI trên điện thoại; Thanh Tùng trải nghiệm website và nhận xét độ mượt. Chưa có bản ghi chi tiết từng thao tác hoặc mức trợ giúp.'],
], [4.1, 13.1], size=9.5)
sub('Bảng kết quả từng người')
table(['Mã', 'Người thử và thiết bị', 'Nội dung kiểm tra', 'Kết quả và phản hồi', 'Ngày thử và thử lại'], [
    ['P01', 'Nguyễn Lê Phúc Nguyên. Sử dụng laptop.', 'Kiểm tra UI, nội dung dịch và kết quả ghép của AI Matchmaker theo yêu cầu nhập vào.', 'Phát hiện lỗi dịch trên UI. Với AI Matchmaker, ghi nhận kết quả ghép đúng yêu cầu trong tình huống đã thử.', '10/11/2026. Chưa có kết quả thử lại lỗi dịch được xác nhận.'],
    ['P02', 'Bùi Minh Hải. Sử dụng điện thoại.', 'Dùng web trên điện thoại để kiểm tra giao diện.', 'Phát hiện chữ bị đè lên nhau trên màn hình điện thoại, ảnh hưởng khả năng đọc nội dung.', '10/11/2026. Chưa có kết quả thử lại lỗi hiển thị được xác nhận.'],
    ['P03', 'Trần Thanh Tùng. Chưa ghi nhận thiết bị.', 'Trực tiếp dùng thử website và đánh giá cảm nhận khi sử dụng.', 'Nhận xét website có performance khá mượt. Đây là phản hồi cảm nhận, chưa phải số đo tốc độ hoặc kiểm thử tải.', '10/11/2026. Chưa có số đo thời gian phản hồi hoặc lần thử lại.'],
], [1.0, 4.0, 3.8, 4.8, 3.6], size=9.2)
sub('Manual testing và AI hỗ trợ')
p('Ba người thực hiện manual testing bằng cách trực tiếp sử dụng website ngày 10/11/2026. Phúc Nguyên còn kiểm tra chức năng AI Matchmaker và ghi nhận kết quả ghép phù hợp yêu cầu ở tình huống đã thử. Trong quá trình tổng hợp báo cáo, AI hỗ trợ rà soát mã, lịch sử thay đổi và đề xuất kịch bản thử lại. AI được ghi nhận là công cụ hỗ trợ; số người thử là 3. Việc rà soát mã chưa xác nhận hai lỗi UI đã hết trên website.')
p('Kịch bản thử lại do AI đề xuất: (1) mở đúng trang có lỗi dịch, đổi Việt–Anh và đối chiếu nội dung ở cả hai chiều; (2) mở đúng trang có chữ chồng lấn trên điện thoại của Minh Hải, cuộn trang và đổi chiều màn hình; (3) kiểm tra thêm các chiều rộng 360, 390 và 430 px với nội dung dài ở cả hai ngôn ngữ. Đây là các bước cần thực hiện, chưa được ghi là đã đạt.')
sub('Kết quả và giới hạn của đợt ghi nhận')
p('Phản hồi của 3 người ngày 10/11/2026 ghi nhận 2 điểm tích cực: AI Matchmaker ghép đúng yêu cầu trong tình huống Phúc Nguyên đã thử, và Thanh Tùng cảm nhận website khá mượt. Hai vấn đề UI còn được báo cáo là lỗi dịch và chữ chồng lấn trên điện thoại. Chưa có số lượng tình huống AI, tỷ lệ hoàn thành nhiệm vụ, thời lượng thao tác, điểm hài lòng theo thang đo hoặc kết quả thử thanh toán. Vì vậy, chưa suy rộng phản hồi này thành tỷ lệ ghép đúng của AI, số đo hiệu năng hoặc mức chấp nhận của toàn bộ khách hàng mục tiêu.')
sub('Minh chứng cho mục 4')
p('[CẦN BỔ SUNG MC04] Ảnh lỗi dịch và thiết bị laptop của Phúc Nguyên; yêu cầu nhập và ảnh kết quả AI tương ứng; ảnh chữ đè lên nhau trên điện thoại của Minh Hải; ghi chú phản hồi của Thanh Tùng; URL/bản được thử ngày 10/11/2026 và các bước tái hiện. Phản hồi hiện do nhóm cung cấp, chưa kèm ảnh/video gốc. Bổ sung thời lượng từng nhiệm vụ và ghi chú thử lại sau sửa; báo cáo riêng kết quả tự động và AI hỗ trợ.', size=10)

page_heading('5. MVP Performance & Improvement — Đánh giá và cải tiến')
sub('Những gì hiện có thể chứng minh')
p('Phimium đã triển khai các bước nghiệp vụ cho tìm và chọn tour, báo giá, tạo đơn, nhận kết quả thanh toán, phân công Buddy và gửi thông tin chuyến đi. Manual testing ngày 10/11/2026 với 3 người ghi nhận AI Matchmaker đáp ứng yêu cầu ở tình huống Phúc Nguyên kiểm tra trên laptop và website khá mượt theo cảm nhận của Thanh Tùng. Đồng thời, Phúc Nguyên phát hiện lỗi dịch và Minh Hải phát hiện chữ chồng lấn trên điện thoại. Hai phản hồi tích cực cho thấy sản phẩm đã đáp ứng một phần nhu cầu thử nghiệm, còn hai lỗi UI cần được xử lý và thử lại. [S11]')
p('Nhận xét “khá mượt” là đánh giá định tính của một người thử, chưa phải số đo tải trang, độ trễ hay sức chịu tải. Kết quả ghép đúng của AI cũng giới hạn ở tình huống đã thử; cần lưu yêu cầu, kết quả và mở rộng số tình huống trước khi công bố tỷ lệ chính xác.', size=10)
p('Báo cáo kiểm thử đang lưu trong dự án ghi nhận 16 ca kiểm thử RegistrationOtpTests đạt, 0 lỗi và 0 ca thất bại. Phạm vi gồm đăng ký, xác thực OTP, giới hạn thử sai/gửi lại và xử lý lỗi gửi email. Đây là báo cáo kỹ thuật đã lưu, chưa phải lần chạy lại trong quá trình soạn tài liệu, và không chứng minh toàn bộ booking, SePay hay AI đã được nghiệm thu. [S10]')
sub('Các cải tiến kỹ thuật đã được ghi nhận')
table(['Vấn đề phát hiện', 'Bằng chứng', 'Cách sửa và trạng thái', 'Kết quả thử lại'], [
    ['Yêu cầu trải nghiệm cụ thể bị thay bởi chủ đề quá rộng, có thể gợi ý sai tour.', 'Nhật ký 26/10 ghi tình huống muốn món Hàn nhưng nhận tour món Hoa. [S7]', 'Đã sửa: giữ yêu cầu cụ thể, đối chiếu dữ kiện tour và cho phép không có kết quả.', 'Có kiểm tra kỹ thuật ghi trong nhật ký; chưa có tỷ lệ ghép đúng trên người dùng/model thật.'],
    ['Tour bị loại vì địa chỉ TP.HCM không khớp “Ho Chi Minh City”.', 'Tình huống lọc khu vực trong nhật ký 29/10. [S8]', 'Đã sửa: chuẩn hóa tên tương đương, đọc thêm nội dung và lịch trình đúng tour.', 'Nhật ký ghi 64 kiểm tra giả lập đạt; chưa phải nghiệm thu Gemini và dữ liệu triển khai thật.'],
    ['Tour phù hợp bị loại do diễn đạt khác hoặc thiếu tag trùng.', 'Nhật ký ngữ nghĩa và bộ lọc tag ngày 30/10. [S9]', 'Đã sửa: dùng đánh giá ngữ nghĩa và trích dẫn; nới tag tour trong luồng câu tự do có kiểm chứng.', 'Nhật ký ghi 65 kiểm tra ngữ nghĩa và 62 kiểm tra bộ lọc đạt; đều dùng dependency/HTTP giả lập.'],
    ['Trạng thái chuyển về từ cổng thanh toán không đủ để xác nhận đã nhận tiền.', 'Quy tắc và luồng tích hợp hiện tại. [S3]', 'Đã có logic kiểm tra thông báo SePay, số tiền, giao dịch lặp, tiền đến muộn và đơn hết hạn.', 'Tài liệu ghi chưa thử sandbox thực tế; cần quay toàn luồng và đối chiếu kết quả.'],
], [4.0, 3.8, 5.0, 4.4], size=9)
note('Các số kiểm tra giả lập thuộc từng đợt sửa, có thể trùng phạm vi; không cộng thành tổng ca kiểm thử hoặc số người. Những vấn đề trên là tình huống kỹ thuật đã ghi nhận, chưa gắn với người thử cụ thể nếu thiếu biên bản.')
sub('Cải tiến từ phản hồi người dùng và việc dự định làm')
table(['Vấn đề phát hiện', 'Bằng chứng', 'Cách sửa và trạng thái', 'Kết quả thử lại'], [
    ['Lỗi dịch trên giao diện.', 'Nguyễn Lê Phúc Nguyên phát hiện trên laptop ngày 10/11/2026. [S11] Chưa có ảnh hoặc vị trí lỗi cụ thể.', 'Có thay đổi liên quan trong commit f6ce6bb về cập nhật nội dung khi đổi ngôn ngữ. Cần đối chiếu lỗi Phúc Nguyên báo; chưa xác nhận đây là bản sửa đúng lỗi đó. [S12]', 'Chưa có kết quả thử lại từ Phúc Nguyên. Cần kiểm tra lại đúng trang và nội dung sau khi cập nhật.'],
    ['Chữ bị đè lên nhau khi dùng web trên điện thoại.', 'Bùi Minh Hải phát hiện trên điện thoại ngày 10/11/2026. [S11] Chưa có ảnh và kích thước màn hình.', 'Dự định sửa: tái hiện đúng trang, điều chỉnh xuống dòng, chiều rộng, khoảng cách và bố cục ở màn hình nhỏ; kiểm tra cả hai ngôn ngữ.', 'Chưa có kết quả thử lại từ Minh Hải. Cần ảnh trước/sau và xác nhận nội dung đọc được, không chồng lấn.'],
], [3.4, 4.0, 5.5, 4.3], size=9)
p('[CẦN BỔ SUNG MC05] Gắn ảnh trước/sau, ngày và commit sửa đúng từng lỗi; ghi người thử lại và kết quả. Lịch sử có thay đổi ngôn ngữ và responsive, nhưng chưa đủ để đánh dấu hai phản hồi trên là đã xử lý xong khi chưa tái hiện và thử lại đúng tình huống. [S12]', size=10)
p('Các việc hiện đề xuất: kiểm tra người dùng có hiểu bước chọn ca và trạng thái chờ Buddy; thử lại kết quả AI bằng model thật; hoàn thiện liên hệ hỗ trợ từ chân trang; và rà soát điều kiện gửi đánh giá theo thời điểm chuyến đi. Backend đánh giá hiện kiểm tra chủ đơn, Buddy và đánh giá trùng nhưng chưa bắt buộc đơn đã hoàn tất, nên cần xác nhận quy tắc sản phẩm trước khi mở rộng. Những đề xuất này chưa được tính là thay đổi đã hoàn thành. [S2, S5]')

page_heading('6. Readiness for Business Development — Mức độ sẵn sàng kinh doanh')
p('Đánh giá hiện tại là chạy thử có điều kiện. Phimium có các thành phần để tổ chức một đợt thử nghiệm nhỏ do nhóm trực tiếp vận hành. Chưa đủ minh chứng để kết luận có thể mở bán rộng rãi hoặc tiếp nhận giao dịch tự động mà không cần theo dõi. Việc nhận khách trả tiền cần chờ nghiệm thu thanh toán, dữ liệu ca/Buddy và quy trình xử lý phát sinh.')
table(['Điều kiện', 'Hiện trạng', 'Việc phải xác nhận trước khi thử bán'], [
    ['Luồng đặt chỗ', 'Có chọn ca, số khách, báo giá, điểm đón, tạo đơn và hết hạn giữ chỗ. [S2, S3]', 'Chạy hết một đơn trên bản triển khai; thử hết chỗ, thiếu dữ liệu, hủy và hết hạn.'],
    ['Thanh toán', 'Có tích hợp SePay và nhận thông báo; chưa có minh chứng sandbox thật. [S3]', 'Nghiệm thu sandbox; đối chiếu số tiền và trạng thái đơn; phân công người xử lý giao dịch cần kiểm tra.'],
    ['Lịch tour và Buddy', 'Có mô hình ca, chỗ trống, kiểm tra xung đột lịch và phân công nhiều Buddy. [S3, S4]', 'Có ca tương lai và Buddy thật xác nhận tham gia; bảo đảm đủ người theo quy tắc số Buddy bằng số khách.'],
    ['Xác nhận và hỗ trợ', 'Có email xác nhận/cập nhật Buddy; liên kết hỗ trợ và liên hệ ở chân trang còn là đường dẫn neo. [S3, S5]', 'Nhận được email thật; công bố kênh liên hệ có người phụ trách và cách xử lý hủy/đối soát.'],
    ['Khách hàng và chất lượng', 'Có 3 người thử ngày 10/11/2026. AI ghép đúng yêu cầu theo lượt thử của Phúc Nguyên; Thanh Tùng nhận xét web khá mượt; còn lỗi dịch và chữ chồng lấn trên điện thoại. [S11]', 'Sửa và thử lại hai lỗi UI; lưu minh chứng AI và phản hồi hiệu năng; bổ sung kết quả toàn luồng từ khách mục tiêu.'],
    ['Dữ liệu và vận hành', 'Tài liệu nêu các bước cập nhật dữ liệu/schema cần áp dụng; chưa xác nhận đã hoàn tất trên môi trường chạy. [S3, S4]', 'Kiểm tra cấu trúc dữ liệu, lịch trình, email, cấu hình tích hợp và khả năng khôi phục trước khi đón khách.'],
], [3.1, 7.2, 6.9], size=9.1)
sub('Phạm vi chạy thử phù hợp')
p('Có thể mời một nhóm nhỏ khách mục tiêu, sử dụng số tour và ca đã được nhóm xác nhận, với Buddy được bố trí trước và một người vận hành theo dõi đơn. Quy mô từng ca cần giới hạn theo chỗ trống và số Buddy thực sự có thể phục vụ. Trong thời gian chưa nghiệm thu SePay, chỉ thực hiện đặt và thanh toán trong môi trường thử nghiệm; chưa dùng kết quả đó để tuyên bố đã bán tour thành công.')
sub('Các việc tiếp theo để chuyển sang thử bán')
bullet('Hoàn tất minh chứng toàn luồng sandbox và xác nhận dữ liệu trên bản triển khai, gồm đơn, thanh toán, Buddy và email.')
bullet('Xử lý lỗi dịch trên laptop và chữ chồng lấn trên điện thoại, mời Phúc Nguyên và Minh Hải thử lại; bổ sung tình huống AI và số đo hiệu năng để đối chiếu phản hồi của Thanh Tùng.')
bullet('Chốt lịch tour, chi phí phục vụ Buddy, kênh hỗ trợ và người xử lý trường hợp thiếu Buddy, hủy tour hoặc giao dịch cần đối soát.')
p('Khi các điều kiện trên có kết quả và minh chứng cụ thể, nhóm có thể chuyển sang thử bán giới hạn và đo tỷ lệ hoàn thành đơn, tỷ lệ thanh toán, phản hồi sau chuyến đi và chi phí phục vụ mỗi đơn. Hiện chưa có cơ sở để công bố doanh thu, tỷ lệ chuyển đổi, độ chính xác AI hoặc khả năng chịu tải.')

sub('Danh mục nguồn và minh chứng đang có')
note('Nguồn dưới đây gồm mã nguồn, tài liệu dự án và phản hồi người thử do nhóm cung cấp. Đường dẫn bắt đầu BE hoặc FE tính từ thư mục gốc Phimium. Các tài liệu kỹ thuật có thể phản ánh từng thời điểm; trạng thái cuối cần được đối chiếu với bản triển khai.')
sources = [
    ('S1', 'README.md; định hướng khách hàng và mô hình trải nghiệm có Buddy. Lịch sử commit của kho Phimium.'),
    ('S2', 'FE/Phimium-FE/src/pages/Activities/toursFilter.js; pages/ActivityDetail/useActivityDetail.js; pages/UserDashboard; BE/src/main/java/com/be/service/impl/FeedBackServiceImpl.java.'),
    ('S3', 'BE/docs/REGISTRATION-SEPAY.md; REGISTRATION-PICKUP.md; ADMIN-BOOKING.md; BOOKING-EMAILS.md; các service booking/payment hiện tại.'),
    ('S4', 'BE/docs/AI-SMART-MATCHMAKER.md; BuddyMatchingServiceImpl.java; RegistrationRequest.java; FE/Phimium-FE/src/features/aiMatchmaker/AiMatchmakerModal.jsx.'),
    ('S5', 'BE/src/main/java/com/be/config/CorsConfig.java; FE/Phimium-FE/vercel.json; src/components/layout/SiteFooter.jsx; src/routes/paths.js.'),
    ('S6', 'Các commit được ghi mã ở mục 2. Nhánh hiện đọc có commit cuối f6ce6bb ngày 08/11/2026; mã đang làm việc có thể chứa thay đổi ngoài mốc này.'),
    ('S7', 'BE/docs/AI-MATCHING-CHANGES-2026-10-26.md; có phần cập nhật ngày 28/10/2026.'),
    ('S8', 'BE/docs/AI-LOCATION-MATCHING-2026-10-29.md; ghi rõ phạm vi kiểm tra giả lập và phần chưa triển khai/nghiệm thu thật.'),
    ('S9', 'BE/docs/AI-SEMANTIC-MATCHING-2026-10-30.md; AI-TOUR-TAG-FILTER-2026-10-30.md; kết quả từng đợt kiểm tra kỹ thuật.'),
    ('S10', 'BE/target/surefire-reports/com.be.RegistrationOtpTests.txt và BE/src/test/java/com/be/RegistrationOtpTests.java; báo cáo 16 ca kiểm thử OTP đạt.'),
    ('S11', 'Thông tin nhóm cung cấp ngày 03/12/2026 về lượt dùng thử của cả 3 người ngày 10/11/2026: Nguyễn Lê Phúc Nguyên dùng laptop, phát hiện lỗi dịch và kiểm tra AI ghép đúng yêu cầu; Bùi Minh Hải dùng điện thoại, phát hiện chữ đè lên nhau; Trần Thanh Tùng nhận xét web khá mượt.'),
    ('S12', 'Commit f6ce6bb ngày 08/11/2026 sửa cập nhật ngôn ngữ ở danh sách/chi tiết tour; commit 98b9765 ngày 04/10/2026 bổ sung responsive ở một số màn hình. Chưa xác nhận các commit này xử lý đúng lỗi của hai người thử.'),
]
for code, text in sources:
    note(f'[{code}] {text}')

sub('Phần cần bổ sung trước khi nộp')
p('MC01: ảnh giao diện và link web đã xác nhận. MC02: ảnh cũ/mới hoặc Figma. MC03: video demo, mã đơn và video dự phòng. MC04: ảnh/ghi chép 3 người thử ngày 10/11/2026, hai lỗi UI, yêu cầu/kết quả AI và phản hồi hiệu năng. MC05: bản sửa đúng từng lỗi và kết quả thử lại. Dùng các dữ liệu này để cập nhật kết luận sẵn sàng trước buổi đánh giá.', size=10)

# Page number only, to make the review document easy to reference.
foot = section.footer.paragraphs[0]
foot.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = foot.add_run('Phimium OC1  |  ')
run.font.name = 'Arial'; run.font.size = Pt(8)
field = OxmlElement('w:fldSimple'); field.set(qn('w:instr'), 'PAGE')
foot._p.append(field)
# Neutralize template borders, including inherited title rules from Word.
for style in doc.styles:
    for border in list(style._element.findall('.//' + qn('w:pBdr'))):
        border.getparent().remove(border)
for para in doc.paragraphs:
    for border in list(para._p.findall('.//' + qn('w:pBdr'))):
        border.getparent().remove(border)
for name in ['Title', 'Subtitle', 'Normal']:
    props = doc.styles[name]._element.get_or_add_pPr()
    borders = OxmlElement('w:pBdr')
    for edge in ['top', 'bottom', 'left', 'right', 'between']:
        border = OxmlElement('w:' + edge)
        border.set(qn('w:val'), 'nil')
        borders.append(border)
    props.append(borders)
doc.save(OUT)
print(OUT)
print('paragraphs', len(doc.paragraphs), 'tables', len(doc.tables))
