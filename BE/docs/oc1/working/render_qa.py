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
pdf = base/'Phimium_OC1_V3_QA.pdf'
if not pdf.is_file() or pdf.stat().st_size < 1000:
    raise RuntimeError('The PDF exported by native Microsoft Word is missing')

# Windows bundle has no LibreOffice. Use the PDF exported from the actual DOCX
# by native Word, then retain the packaged renderer's sizing and rasterization.
def native_word_pdf(doc_path, profile, out_dir, stem, verbose=False):
    return str(pdf), 'Rendered from the generated DOCX using native Microsoft Word'
module.convert_to_pdf = native_word_pdf
sys.argv = [str(renderer), str(base.parent/'Phimium_OC1_V3_Ba_nguoi_thu_10-11.docx'), '--output_dir', str(base/'pages_v3')]
module.main()
