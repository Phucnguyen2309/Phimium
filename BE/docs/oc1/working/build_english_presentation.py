from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / 'Phimium_OC1_English_V4_Readiness_Table.docx'
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
sec.left_margin, sec.right_margin = Cm(1.9), Cm(1.9)
sec.footer_distance = Cm(.8)

for name in ['Normal', 'Title', 'Subtitle', 'Heading 1', 'Heading 2']:
    st = doc.styles[name]
    st.font.name = 'Arial'
    st.font.color.rgb = RGBColor(0, 0, 0)
    st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Arial')
    st.paragraph_format.space_after = Pt(7)
doc.styles['Normal'].font.size = Pt(11)
doc.styles['Normal'].paragraph_format.line_spacing = 1.12
doc.styles['Normal'].paragraph_format.widow_control = True
doc.styles['Title'].font.size = Pt(23)
doc.styles['Title'].font.bold = True
doc.styles['Subtitle'].font.size = Pt(11)
for name, size in [('Heading 1', 15), ('Heading 2', 11.5)]:
    st = doc.styles[name]
    st.font.size = Pt(size)
    st.font.bold = True
    st.paragraph_format.space_before = Pt(12)
    st.paragraph_format.keep_with_next = True

doc.core_properties.title = 'Phimium OC1 English Presentation Content'
doc.core_properties.subject = 'Six rubric sections with slide copy and speaker notes'
doc.core_properties.author = 'Phimium Team'

def p(text, style=None, size=None):
    para = doc.add_paragraph(text, style)
    if size:
        for run in para.runs:
            run.font.size = Pt(size)
    return para

def heading(text, new_page=False):
    para = p(text, 'Heading 1')
    para.paragraph_format.page_break_before = new_page
    return para

def sub(text):
    return p(text, 'Heading 2')

def bullet(text):
    para = p('• ' + text)
    para.paragraph_format.left_indent = Cm(.35)
    para.paragraph_format.first_line_indent = Cm(-.35)
    return para

def table(headers, rows, widths, size=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for col, width in zip(t.columns, widths):
        col.width = Cm(width)
    for c, text in zip(t.rows[0].cells, headers):
        c.text = text
    for values in rows:
        cells = t.add_row().cells
        for c, text in zip(cells, values):
            c.text = text
    pr = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ['top', 'bottom', 'left', 'right', 'insideH', 'insideV']:
        border = OxmlElement('w:' + edge)
        for key, val in [('val', 'single'), ('sz', '5'), ('color', 'D9D9D9')]:
            border.set(qn('w:' + key), val)
        borders.append(border)
    pr.append(borders)
    margins = OxmlElement('w:tblCellMar')
    for edge, value in [('top', '100'), ('bottom', '100'), ('left', '110'), ('right', '110')]:
        el = OxmlElement('w:' + edge)
        el.set(qn('w:w'), value)
        el.set(qn('w:type'), 'dxa')
        margins.append(el)
    pr.append(margins)
    repeat = OxmlElement('w:tblHeader')
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for ri, row in enumerate(t.rows):
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        for ci, cell in enumerate(row.cells):
            cell.width = Cm(widths[ci])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            shd = OxmlElement('w:shd')
            shd.set(qn('w:fill'), 'E7EDF3' if ri == 0 else ('F5F8FA' if ri % 2 == 0 else 'FFFFFF'))
            cell._tc.get_or_add_tcPr().append(shd)
            for para in cell.paragraphs:
                para.paragraph_format.space_after = Pt(2)
                para.paragraph_format.line_spacing = 1.05
                for run in para.runs:
                    run.font.size = Pt(size)
                    run.bold = ri == 0
    spacer = p('')
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = .25
    return t

def notes(*paragraphs):
    sub('Speaker notes')
    for text in paragraphs:
        p(text)

def evidence(text):
    sub('Evidence to show')
    p(text, size=10)

p('Phimium OC1 Presentation Content', 'Title')
p('English slide copy and speaker notes', 'Subtitle')
p('Phimium has implemented the main MVP components and collected early feedback from three testers. Our next step is a controlled pilot, with payment verification, UI fixes and further testing as conditions.', size=10.5)

heading('1. MVP Overview & Core Features')
sub('Slide content')
bullet('Local tours and experiences in Ho Chi Minh City for young people, students and people exploring on their own.')
bullet('Tour search, itineraries, prices and available departures help users make an informed choice.')
bullet('Booking includes guest numbers, a pickup location and a temporary seat reservation.')
bullet('Buddy assignment and AI Matchmaker support recommendations based on user preferences and availability.')
bullet('SePay integration, booking information, confirmation emails and tour/Buddy reviews support the journey.')
p('Current limits: automatic refunds and automatic splitting of large bookings are unavailable. AI recommends existing tours and Buddies. A verified live payment sandbox demonstration remains outstanding.', size=10)
notes(
    'Phimium helps people find local experiences and take part with Buddy support. We focus on users who want clear information about activities and would like someone to accompany them. A Buddy supports participants during the experience.',
    'Our current MVP lets users browse tours, read the itinerary, choose a departure and check the price for their group. They can enter a pickup location, create a booking and continue to the SePay payment page. The system also includes booking status, Buddy information, confirmation emails and feedback for tours and Buddies. AI Matchmaker adds recommendations based on preferences and the available records. These functions are implemented, while the full payment demonstration still needs verification.'
)
evidence('Tour list, tour details, booking form, AI results and booking dashboard screenshots. Website address recorded in project configuration: https://phimiumsaigon.io.vn. Confirm access and the deployed version before presenting it as a live demo.')

heading('2. MVP Development Process', new_page=True)
sub('Slide content')
table(['Period', 'Version', 'Main change', 'Reason'], [
    ['June 2026', 'Foundation', 'Accounts, activities, groups, registration, check-in and feedback.', 'Build the basic participation journey.'],
    ['September 2026', 'Transactions and operations', 'SePay, email verification, Google sign-in and admin tools.', 'Support bookings, payment and daily management.'],
    ['4 October 2026', 'Trip coordination', 'Multiple Buddies, pickup information and mobile UI updates.', 'Help guests and Buddies prepare for the trip.'],
    ['14–15 October 2026', 'AI Matchmaker', 'Buddy matching profiles, itinerary stops and AI integration.', 'Help users choose from their specific preferences.'],
    ['26–30 October 2026', 'AI improvements', 'Location aliases, evidence checks, better filtering and no-match explanations.', 'Reduce unsuitable suggestions and incorrect exclusions.'],
    ['5–8 November 2026', 'AI and language refinements', 'Further AI changes and updates when switching languages.', 'Improve recommendations and bilingual content display.'],
], [2.6, 3.3, 6.9, 4.4])
p('Periods come from commit history and dated development notes. Version labels describe development stages.', size=9.5)
notes(
    'We first built the foundation: accounts, activities and group participation. We then added payment and management tools, followed by better trip coordination and mobile support. In October, we integrated AI Matchmaker and improved how it checks user requirements against real tour information.',
    'One important booking decision was to separate a tour from its individual departures. Users now select a specific date and time. The system checks capacity, calculates the price and temporarily holds the seats. For paid bookings, verified payment confirmation triggers booking fulfilment. This gives us clearer control over availability and booking status.'
)
evidence('Commit history, dated AI development notes and selected screenshots of older and newer screens. These changes document development progress; their effect on usability still needs direct testing.')

heading('3. MVP Demonstration', new_page=True)
sub('Slide content')
for text in [
    '1. Search for a tour and open its details.',
    '2. Review the itinerary, price, available departures and remaining seats.',
    '3. Choose a departure and guest numbers, enter a pickup location and accept the terms.',
    '4. Create a booking and complete payment in the SePay test environment.',
    '5. Check the confirmed booking, assigned Buddies and confirmation email.',
]:
    p(text)
p('AI example: “I want a cultural experience and a coffee stop in Ho Chi Minh City. I am travelling alone and prefer a calm Buddy who speaks Vietnamese.” Select a future date with an available departure.', size=10.5)
p('Demo status: the flow is implemented in code. The complete live sandbox recording still needs verification.', size=10)
notes(
    'Our demonstration follows one booking from tour search to confirmation. We start with a real tour that has an upcoming departure, enough seats and available Buddies. After reviewing the itinerary, the user chooses the departure and guest numbers, adds a pickup point and creates the booking.',
    'For the payment step, we use the test environment. The system must receive and verify the payment notification before confirming payment. Returning to a success page alone does not prove that the payment succeeded. We then compare the booking details, Buddy information and confirmation email. For the AI example, we show the request, the recommendation and its explanation. We still need a verified recording of this complete sandbox journey before presenting it as a completed demonstration.'
)
evidence('A working deployed URL, screenshots of the same booking across each step and an uninterrupted demo video. Prepare a local backup video. Label simulated payment notifications clearly if used for technical checks.')

heading('4. User Testing & Validation', new_page=True)
sub('Slide content')
p('Test date: 10 November 2026. Participants: 3 human testers. Method: manual use of the website and qualitative feedback.')
table(['Tester', 'Device', 'What they tested', 'Result'], [
    ['Nguyễn Lê Phúc Nguyên', 'Laptop', 'UI, translation and AI Matchmaker.', 'Found a translation issue. Reported that AI matching met the requirements in the scenario tested.'],
    ['Bùi Minh Hải', 'Mobile phone', 'Website UI on a phone.', 'Found overlapping text that made content harder to read.'],
    ['Trần Thanh Tùng', 'Laptop', 'General website experience.', 'Reported that the website felt quite smooth to use.'],
], [4.2, 2.5, 4.5, 6.0], size=10)
p('AI support: code review and retest planning during report preparation. AI is recorded separately from the three human testers.', size=10)
p('Evidence limits: participant demographics, target-customer fit, task completion counts, timings and the number of AI scenarios still need documentation.', size=10)
notes(
    'Three people tested Phimium on 10 November 2026. Nguyễn Lê Phúc Nguyên used a laptop to check the interface, translation and AI Matchmaker. He found a translation issue and reported that the AI result matched his requirements in the scenario he tested. Bùi Minh Hải used a phone and found overlapping text. Trần Thanh Tùng used a laptop to try the website and felt that it ran quite smoothly.',
    'This gives us useful early feedback about the interface and the AI feature. We have not recorded task completion times or success rates in the current evidence. We also need more information about the participants before claiming they represent our target customers. The positive AI result applies to the tested scenario, and the performance comment describes one user’s experience.'
)
evidence('Screenshots of the translation and mobile layout issues, Phúc Nguyên’s AI input and result, and Thanh Tùng’s recorded feedback. Add the tested URL, browser, device details and original notes when available.')

heading('5. MVP Performance & Improvement', new_page=True)
sub('Slide content')
bullet('Implemented AI improvements preserve specific requests and check recommendations against real tour information.')
bullet('Location matching and semantic checks reduce incorrect exclusions of suitable tours.')
bullet('Payment confirmation uses verified SePay notifications and checks for duplicate, late and expired transactions.')
sub('Implemented technical improvements and recorded checks')
table(['Issue identified', 'Evidence', 'Fix and status', 'Retest result'], [
    ['Specific experience requirements became broad topics, which could produce unsuitable tour recommendations.',
     'The 26 October development log records a Korean-food request receiving a Chinese-food tour. [S7]',
     'Implemented: preserve specific requirements, verify actual tour facts and allow a no-match result.',
     'Technical checks are documented in the log. No measured matching accuracy across real users or live-model cases is available.'],
    ['A tour was excluded because its TP.HCM address did not match “Ho Chi Minh City”.',
     'Location-filtering case in the 29 October development log. [S8]',
     'Implemented: normalize equivalent location names and check the relevant tour content and itinerary.',
     'The log records 64 simulated checks passed. These checks do not establish acceptance with live Gemini or deployed data.'],
    ['Suitable tours were excluded because their wording differed or their tags did not overlap.',
     'Semantic-verification and tour-tag-filtering logs dated 30 October. [S9]',
     'Implemented: use semantic assessment and source quotations. Relax tour-tag filtering for free-text requests with verified experience evidence.',
     'The logs record 65 semantic checks and 62 filtering checks passed, using simulated dependencies and HTTP responses.'],
    ['The payment gateway return-page status alone could not confirm receipt of payment.',
     'Current SePay integration rules and payment flow. [S3]',
     'Implemented: verify SePay notifications and payment amounts, handle duplicate transactions, late payments and expired bookings.',
     'The integration notes record no live sandbox test. A complete recorded sandbox flow and result reconciliation are still required.'],
], [4.2, 3.6, 5.0, 4.4], size=9.2)
p('The simulated checks belong to separate development rounds and may overlap. Do not add them together as a total test count or count them as human participants.', size=9.5)
notes(
    'We have also made several technical improvements. The matching logic preserves specific requests, accepts equivalent location names and checks experience evidence against actual tour content. It can return no match when there is insufficient support. The payment flow checks SePay notifications, amounts and transaction state instead of relying on a return page.',
    'The development logs record simulated checks for these changes. They verify the tested logic, while live AI behaviour, deployed data and the complete payment sandbox journey still require separate validation.'
)
evidence('Development logs dated 26, 29 and 30 October 2026, plus the SePay integration notes. Show the relevant issue, implemented change and recorded test result together. [S3, S7–S9]')

continued = sub('User feedback and further improvements')
continued.paragraph_format.page_break_before = True
bullet('Positive feedback: AI matching met the request in Phúc Nguyên’s tested scenario.')
bullet('Positive feedback: Thanh Tùng described the website as quite smooth to use.')
bullet('Issues to address: translation on the laptop UI and overlapping text on mobile.')
table(['Issue and evidence', 'Action', 'Current status', 'Retest needed'], [
    ['Translation issue reported by Phúc Nguyên on a laptop.', 'Identify the exact text and language state. Correct the relevant content or language update logic.', 'Related language changes exist in the repository. The exact fix for this report remains unverified.', 'Ask Phúc Nguyên to repeat the same steps and check both languages.'],
    ['Overlapping text reported by Minh Hải on a phone.', 'Reproduce the screen and adjust wrapping, spacing and responsive layout.', 'Proposed action. A confirmed fix and retest result are still needed.', 'Ask Minh Hải to check the same page and capture the result after the fix.'],
], [4.2, 4.6, 4.4, 4.0], size=9.5)
notes(
    'The feedback shows that the MVP can already provide a useful AI suggestion and a smooth experience in the situations reported. It also identifies specific UI problems that we need to address.',
    'For translation, we need to locate the exact text and the language selected when the problem occurs. For mobile layout, we need to reproduce the overlapping text on the affected page and adjust the layout. Related language and mobile changes already exist in the code, but we still need to connect them to these exact reports and confirm the result through retesting. We will keep completed improvements separate from planned actions. We also need response-time measurements and more AI scenarios before making broader performance or accuracy claims.'
)
evidence('Each improvement should link the issue, tester report, screenshot, code change and retest result. Keep the initial test date separate from any future retest date.')

heading('6. Readiness for Business Development', new_page=True)
sub('Slide content')
p('Readiness decision: conditionally ready for a controlled pilot.')
table(['Condition', 'Current status', 'Checks required before trial sales'], [
    ['Booking flow',
     'Departure selection, guest counts, price quotes, pickup details, booking creation and reservation expiry are implemented.',
     'Complete a booking on the deployed site. Test full departures, missing data, cancellation and expiry.'],
    ['Payment',
     'SePay integration and payment notifications exist. A verified live sandbox demonstration is still missing.',
     'Verify sandbox payment amounts and booking status. Assign someone to reconcile transactions needing review.'],
    ['Tour schedules and Buddies',
     'Departures, remaining seats, schedule-conflict checks and multiple-Buddy allocation are implemented.',
     'Confirm real future departures and available Buddies. Current allocation requires one Buddy per guest.'],
    ['Confirmation and support',
     'Confirmation and Buddy-update emails exist. Footer support and contact links still use placeholder anchors.',
     'Verify email delivery. Publish a staffed contact and a clear cancellation and payment-review process.'],
    ['Users and quality',
     'Three testers on 10 November 2026: AI met Phúc Nguyên’s request and Thanh Tùng found the site smooth. Translation and mobile text-overlap issues remain.',
     'Fix and retest both UI issues, save AI evidence and collect complete-journey feedback from target users.'],
    ['Data and operations',
     'Project notes describe required schema and data updates. Completion on the deployed environment remains unverified.',
     'Check the schema, itineraries, email and integrations. Verify recovery procedures before welcoming guests.'],
], [3.1, 7.2, 6.9], size=9.5)
notes(
    'Phimium is conditionally ready for a small pilot with direct team involvement. Its core components are implemented, and three testers have provided early feedback.',
    'Before a paid pilot, we must verify payment and email delivery, confirm schedules and Buddy availability, fix the UI issues and provide a staffed support contact. We need one Buddy per guest under the current rule. Booking and payment completion, response times and post-trip feedback will guide expansion.'
)
sub('Closing statement')
p('Our next step is to verify the complete booking journey, resolve the UI issues and run a small pilot with confirmed tours and Buddies.')
evidence('A verified booking and payment recording, confirmed tour/Buddy schedules, a working support contact, the UI retest results and the updated testing log.')
sub('Sources')
p('Phimium OC1 report V3 and project commit history. Human test feedback: 10 November 2026.', size=9.5)
source_details = p('Development notes: [S3] Registration and SePay; [S7] AI matching changes, 26 October; [S8] Location matching, 29 October; [S9] Semantic matching and tag filtering, 30 October 2026.', size=9)
source_details.paragraph_format.line_spacing = 1.0
source_details.paragraph_format.space_after = Pt(0)

foot = sec.footer.paragraphs[0]
foot.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = foot.add_run('Phimium OC1 English  ')
run.font.name, run.font.size = 'Arial', Pt(8)
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
foot._p.append(field)

for style in doc.styles:
    for border in list(style._element.findall('.//' + qn('w:pBdr'))):
        border.getparent().remove(border)
for name in ['Normal', 'Title', 'Subtitle']:
    borders = OxmlElement('w:pBdr')
    for edge in ['top', 'bottom', 'left', 'right', 'between']:
        border = OxmlElement('w:' + edge)
        border.set(qn('w:val'), 'nil')
        borders.append(border)
    doc.styles[name]._element.get_or_add_pPr().append(borders)
doc.save(OUT)
print(str(OUT))
print('Sections:', len([p for p in doc.paragraphs if p.style.name == 'Heading 1']))

