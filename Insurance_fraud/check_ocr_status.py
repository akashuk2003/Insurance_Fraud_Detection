try:
    import pytesseract
    from PIL import Image
    print("pytesseract is installed.")
    try:
        # Check if tesseract is actually callable (this usually fails if binary is missing)
        print(f"Tesseract version: {pytesseract.get_tesseract_version()}")
        print("OCR STATUS: READY (Real OCR will be used)")
    except Exception as e:
        print(f"Tesseract binary not found or error: {e}")
        print("OCR STATUS: SIMULATION (Mocked text will be used)")
except ImportError:
    print("pytesseract not installed.")
    print("OCR STATUS: SIMULATION (Mocked text will be used)")
