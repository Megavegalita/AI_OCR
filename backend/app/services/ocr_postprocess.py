"""OCR Post-processing for Vietnamese text correction."""

import re
from typing import Optional


class OCRPostProcessor:
    """Post-process OCR results to improve Vietnamese text recognition."""

    # Common Vietnamese words in invoices
    VIETNAMESE_WORDS = {
        # Invoice terms
        "hoadon": "hóa đơn",
        "thanhtoan": "thanh toán",
        "tongthanhtien": "tổng thành tiền",
        "tongcong": "tổng cộng",
        "tienkhachtra": "tiền khách trả",
        "tienthira": "tiền thừa",
        "xincamon": "xin cảm ơn",
        "hengaplai": "hẹn gặp lại",
        "quykhach": "quý khách",
        "khachle": "khách lẻ",
        "thungan": "thu ngân",
        "banhang": "bán hàng",
        # Common products - variations
        "suatuoiduongden": "sữa tươi đường đen",
        "sura tuoiduongden": "sữa tươi đường đen",
        "sura tuoi duong den": "sữa tươi đường đen",
        "sura tuoi duongden": "sữa tươi đường đen",
        "sua tuoi duong den": "sữa tươi đường đen",
        "sua tuoi duongden": "sữa tươi đường đen",
        "yaourtdau": "yaourt đậu",
        "yaourt dau": "yaourt đậu",
        "yaourt đau": "yaourt đậu",
        "liptongo": "lipton go",
        "lipton go": "lipton go",
        "tralaivai": "trà lái vải",
        "tra laivai": "trà lái vải",
        "tra lai vai": "trà lái vải",
        "tra lai vải": "trà lái vải",
        "milodam": "milo đá",
        "milo dam": "milo đá",
        "milo da": "milo đá",
        # Common phrases
        "ngay": "ngày",
        "vao": "vào",
        "gira": "giờ ra",
        "glra": "giờ ra",
        "dongia": "đơn giá",
        "d.gia": "đơn giá",
        "soluong": "số lượng",
        "sl": "SL",
        "thanhtien": "thành tiền",
        "tt": "TT",
        # Common invoice fields
        "tong thanh tien": "tổng thành tiền",
        "tong cong": "tổng cộng",
        "tien khach tra": "tiền khách trả",
        "tien thira": "tiền thừa",
        "xin cam on": "xin cảm ơn",
        "xin cam on,": "xin cảm ơn,",
        "hen gap lai": "hẹn gặp lại",
        "hen gap lai quy khach": "hẹn gặp lại quý khách",
        "quy khach": "quý khách",
        "quy khach!": "quý khách!",
        "khach le": "khách lẻ",
        "thu ngan": "thu ngân",
        "ban hang": "bán hàng",
        # Numbers and amounts
        "vat": "VAT",
        "vat(100%)": "VAT(100%)",
        "vat (100%)": "VAT(100%)",
    }

    # Patterns to fix spacing issues
    SPACING_PATTERNS = [
        # Fix missing spaces before numbers (but not in dates/times)
        (r"([a-zA-ZÀ-ỹ])(\d{4,})", r"\1 \2"),  # Years
        (r"([a-zA-ZÀ-ỹ])(\d{1,3}[,.]\d{3})", r"\1 \2"),  # Amounts
        (r"(\d)([a-zA-ZÀ-ỹ])", r"\1 \2"),
        # Fix missing spaces after colons
        (r":([a-zA-ZÀ-ỹ])", r": \1"),
        # Fix missing spaces before common words
        (r"([a-zA-ZÀ-ỹ])(Tong|Tien|VAT|SL|TT|Powered)", r"\1 \2"),
        # Fix missing spaces in common phrases
        (r"([a-zA-ZÀ-ỹ])(thanh|tien|khach|thira|cong)", r"\1 \2"),
        # Fix missing spaces after commas
        (r",([a-zA-ZÀ-ỹ])", r", \1"),
        # Fix multiple spaces
        (r" {2,}", " "),
    ]

    @classmethod
    def fix_vietnamese_words(cls, text: str) -> str:
        """
        Fix common Vietnamese word recognition errors.

        Args:
            text: OCR text to fix

        Returns:
            Fixed text
        """
        result = text
        # Sort by length (longest first) to avoid partial replacements
        sorted_words = sorted(cls.VIETNAMESE_WORDS.items(), key=lambda x: len(x[0]), reverse=True)

        for wrong, correct in sorted_words:
            # Try multiple replacement strategies for better coverage
            # 1. Exact match (case-insensitive) - most reliable
            result = re.sub(re.escape(wrong), correct, result, flags=re.IGNORECASE)
            
            # 2. With word boundaries for standalone words
            pattern_boundary = re.compile(r'\b' + re.escape(wrong) + r'\b', re.IGNORECASE)
            result = pattern_boundary.sub(correct, result)
            
            # 3. Simple string replacement (handles all cases)
            result = result.replace(wrong, correct)
            result = result.replace(wrong.lower(), correct)
            result = result.replace(wrong.upper(), correct)
            result = result.replace(wrong.capitalize(), correct)
            
            # 4. Handle variations with spaces
            wrong_no_space = wrong.replace(" ", "")
            if wrong_no_space != wrong:
                result = result.replace(wrong_no_space, correct)
                result = re.sub(re.escape(wrong_no_space), correct, result, flags=re.IGNORECASE)

        return result

    @classmethod
    def fix_spacing(cls, text: str) -> str:
        """
        Fix spacing issues in OCR text.

        Args:
            text: OCR text to fix

        Returns:
            Text with fixed spacing
        """
        result = text

        # Apply spacing patterns
        for pattern, replacement in cls.SPACING_PATTERNS:
            result = re.sub(pattern, replacement, result)

        # Fix multiple spaces
        result = re.sub(r" +", " ", result)

        # Fix spaces before punctuation (except colons and periods in numbers)
        result = re.sub(r" +([,;!?])", r"\1", result)

        # Fix spaces after opening parentheses
        result = re.sub(r"\( +", "(", result)

        # Fix spaces before closing parentheses
        result = re.sub(r" +\)", ")", result)
        
        # Fix spaces around colons (but keep in times/dates)
        result = re.sub(r" :", ":", result)
        result = re.sub(r":([a-zA-ZÀ-ỹ])", r": \1", result)
        
        # Fix spaces around periods (but keep in numbers)
        result = re.sub(r" \.", ".", result)
        result = re.sub(r"\.([a-zA-ZÀ-ỹ])", r". \1", result)

        return result.strip()

    @classmethod
    def fix_common_errors(cls, text: str) -> str:
        """
        Fix common OCR errors.

        Args:
            text: OCR text to fix

        Returns:
            Fixed text
        """
        result = text

        # Fix common character recognition errors
        replacements = {
            "P0S": "POS",
            "P0S365": "POS365",
            "GOVap": "GỐ VAP",
            "SOT.!": "SỐT.!",
            "n:B.5[A]": "Mã: B.5[A]",
            "n:": "Mã:",
            "achhang:": "Bán hàng:",
            "achhang": "Bán hàng",
            "hungan:": "Thu ngân:",
            "hungan": "Thu ngân",
            "enhang": "Bán hàng",
            "D.gia": "Đơn giá",
            "hengop": "hẹn gặp",
            "lalquykhach": "lại quý khách",
            "hengop lalquykhach": "hẹn gặp lại quý khách",
            "xincamon": "xin cảm ơn",
            "xincamon,": "xin cảm ơn,",
            "hengop lal": "hẹn gặp lại",
            "quykhach": "quý khách",
            "quykhach!": "quý khách!",
            "Powered by": "Powered by",
            "Poweredby": "Powered by",
            "POS 365": "POS365",
            "POS365.VN": "POS365.VN",
        }

        for wrong, correct in replacements.items():
            result = result.replace(wrong, correct)

        return result

    @classmethod
    def post_process(cls, text: str) -> str:
        """
        Apply all post-processing steps to OCR text.

        Args:
            text: Raw OCR text

        Returns:
            Post-processed text
        """
        if not text:
            return text

        # Step 1: Fix common errors (most specific first)
        result = cls.fix_common_errors(text)

        # Step 2: Fix Vietnamese words (before spacing to avoid breaking patterns)
        result = cls.fix_vietnamese_words(result)

        # Step 3: Fix spacing (after word fixes to clean up)
        result = cls.fix_spacing(result)
        
        # Step 4: Final cleanup - remove extra blank lines
        lines = result.split('\n')
        cleaned_lines = []
        for line in lines:
            cleaned_line = line.strip()
            if cleaned_line:  # Keep non-empty lines
                cleaned_lines.append(cleaned_line)
            elif cleaned_lines and cleaned_lines[-1]:  # Keep single blank line between sections
                cleaned_lines.append('')
        result = '\n'.join(cleaned_lines).strip()

        return result

