from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

BASE = Path(__file__).resolve().parent
SOURCE = BASE.parent / 'Phimium_OC1_English_V4_Readiness_Table.docx'
OUT = BASE.parent / 'Phimium_OC1_English_Speaking_Script.docx'
doc = Document(SOURCE)
body = doc._element.body
for element in list(body):
    if element.tag != qn('w:sectPr'):
        body.remove(element)

doc.styles['Normal'].font.size = Pt(11)
doc.styles['Normal'].paragraph_format.line_spacing = 1.15
doc.styles['Normal'].paragraph_format.space_after = Pt(8)
doc.styles['Heading 1'].font.size = Pt(14)
doc.styles['Heading 1'].paragraph_format.space_before = Pt(14)
doc.styles['Heading 1'].paragraph_format.space_after = Pt(7)
doc.styles['Heading 1'].paragraph_format.page_break_before = False
doc.core_properties.title = 'Phimium OC1 English Speaking Script'
doc.core_properties.subject = 'Complete speaking script based on the six OC1 rubric sections'
doc.core_properties.author = 'Phimium Team'

script = [
    ('Opening', [
        'Good morning everyone. Today, our team will present Phimium, a platform for local tours and experiences in Ho Chi Minh City with Buddy support. We will explain what our MVP includes, how it developed, what our testers found, and what we need before a business pilot.'
    ]),
    ('1. MVP Overview and Core Features', [
        'First, Phimium focuses on young people, students and people who want to explore on their own. These users may want clear activity information and someone to accompany them. A Buddy supports participants during the experience.',
        'Our MVP lets users search for tours, read itineraries, compare prices and select an available departure. They can choose guest numbers, enter a pickup location and create a booking. The system also includes SePay payment integration, booking status, Buddy information, confirmation emails and reviews.',
        'AI Matchmaker adds recommendations based on preferences and available tour and Buddy records. It helps users find a suitable option from what the platform actually offers. Automatic refunds and automatic splitting of large bookings are outside the current scope.'
    ]),
    ('2. MVP Development Process', [
        'Next, let us explain how the product developed. In June 2026, we built the foundation, including accounts, activities, groups and registration. In September, we added payment, email verification, Google sign-in and management tools.',
        'In October, we improved trip coordination with pickup details, multiple Buddies and mobile UI updates. We also integrated AI Matchmaker. Later changes improved location matching, experience checks and bilingual content.',
        'One important decision was to separate each tour from its departures. Users choose a specific date and time. The system checks capacity, calculates the price and temporarily holds seats. For paid bookings, it completes the booking process after verified payment confirmation. This helps us manage availability and booking status more clearly.'
    ]),
    ('3. MVP Demonstration', [
        'The demonstration follows one booking from search to confirmation. The user searches for a tour, opens its details and checks the itinerary, price and available departures. They then select a departure, choose guest numbers, enter a pickup point and accept the terms.',
        'After creating the booking, the user continues to the SePay test environment. The system must receive and verify the payment notification before confirming payment. We then check the booking, assigned Buddies and confirmation email.',
        'For AI Matchmaker, an example request is: “I want a cultural experience and a coffee stop in Ho Chi Minh City. I am travelling alone and prefer a calm Buddy who speaks Vietnamese.” We show the request, recommendation and explanation.',
        'The flow is implemented in code. We still need a verified recording of the complete live sandbox journey before reporting the full payment demonstration as completed.'
    ]),
    ('4. User Testing and Validation', [
        'We also collected feedback through manual testing with three people on the tenth of November, 2026.',
        'Nguyễn Lê Phúc Nguyên used a laptop to test the interface, translation and AI Matchmaker. He found a translation issue. In the AI scenario he tested, he reported that the matching result met his requirements.',
        'Bùi Minh Hải used a mobile phone to test the website interface. He found overlapping text, which made some content harder to read.',
        'Trần Thanh Tùng used a laptop to try the website. He reported that it felt quite smooth to use.',
        'These results give us early feedback on the UI and AI feature. We still need broader testing with target customers, task completion data and recorded timings. The positive AI result applies to the tested scenario. The performance comment describes Thanh Tùng’s experience. AI also supported code review and retest planning during report preparation, separately from the three human testers.'
    ]),
    ('5. MVP Performance and Improvement', [
        'The development records also document four technical improvements.',
        'First, a specific request could become a topic that was too broad. For example, a Korean-food request received a Chinese-food tour. We changed the matching logic to preserve specific requirements, check real tour facts and allow a no-match result.',
        'Second, location wording could exclude a suitable tour. An address written as TP.HCM did not match Ho Chi Minh City. We added equivalent location names and checked the tour content and itinerary.',
        'Third, different wording or missing overlapping tags could also exclude suitable tours. We added semantic assessment and source quotations. For free-text requests, the system can use verified experience evidence instead of requiring overlapping tour tags.',
        'Fourth, returning to a payment success page alone could not confirm receipt of payment. The implemented payment logic checks SePay notifications, amounts, duplicate transactions, late payments and expired bookings.',
        'The logs record 64 simulated location checks, 65 semantic checks and 62 filtering checks passed. These are separate development groups with possible overlap. They support the tested logic, while live AI and the full sandbox payment flow still need separate validation.',
        'The user-reported translation and mobile layout issues also need confirmed fixes and retesting. Related code changes exist, but we have not confirmed that they resolve these exact reports. We need to reproduce each issue, make the relevant change and ask the testers to repeat their steps. We will keep completed fixes separate from planned actions.'
    ]),
    ('6. Readiness for Business Development', [
        'Finally, we consider Phimium conditionally ready for a small, controlled pilot with direct team involvement.',
        'Before a paid pilot, we need to verify the booking, payment and email flow, confirm actual tour schedules and Buddy availability, and fix the reported UI issues. We also need a staffed support contact, a process for payment review, and checks on deployed data and recovery procedures.',
        'The current allocation rule requires one Buddy per guest, so the pilot must fit our available capacity. We will then measure booking and payment completion, response times and feedback after the trip before deciding when to expand.'
    ]),
    ('Closing', [
        'Phimium has implemented its main MVP components and received early feedback from three testers. Our next step is to verify the complete journey, resolve the UI issues and run a small pilot with confirmed tours and Buddies. Thank you for listening.'
    ]),
]

doc.add_paragraph('Phimium OC1 Speaking Script', 'Title')
doc.add_paragraph('English script for the six OC1 rubric sections', 'Subtitle')
word_count = sum(len(p.split()) for _, paragraphs in script for p in paragraphs)
intro = doc.add_paragraph(f'Khoảng {word_count:,} từ. Thời lượng tham khảo 8–10 phút, chưa tính thao tác demo. Các tiêu đề dùng để theo dõi slide, không cần đọc thành tiếng.')
for run in intro.runs:
    run.font.size = Pt(9.5)

for title, paragraphs in script:
    if title in ['Opening', 'Closing']:
        doc.add_paragraph(title, 'Heading 2')
    else:
        doc.add_paragraph(title, 'Heading 1')
    for paragraph in paragraphs:
        doc.add_paragraph(paragraph)

for section in doc.sections:
    for paragraph in section.footer.paragraphs:
        for run in paragraph.runs:
            run.text = run.text.replace('Phimium OC1 English', 'Phimium OC1 Script')

doc.save(OUT)
print(str(OUT))
print('Script words:', word_count)
