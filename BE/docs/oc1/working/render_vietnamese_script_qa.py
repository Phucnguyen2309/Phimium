from pathlib import Path
import importlib.util
import os
import sys

base = Path(__file__).resolve().parent
runtime = Path('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies')
os.environ['PATH'] = str(runtime/'native/poppler/Library/bin') + os.pathsep + os.environ['PATH']
renderer = Path('C:/Users/nguye/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents/render_docx.py')
spec = importlib.util.spec_from_file_location('docx_renderer', renderer)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
pdf = base/'Phimium_OC1_Vietnamese_Script_QA.pdf'
if not pdf.is_file() or pdf.stat().st_size < 1000:
    raise RuntimeError('The native Word PDF export is missing')
def native_word_pdf(doc_path, profile, out_dir, stem, verbose=False):
    return str(pdf), 'Rendered from the Vietnamese speaking script using native Microsoft Word'
module.convert_to_pdf = native_word_pdf
sys.argv = [str(renderer), str(base.parent/'Phimium_OC1_Script_Thuyet_Trinh_Tieng_Viet.docx'), '--output_dir', str(base/'pages_vietnamese_script')]
module.main()
