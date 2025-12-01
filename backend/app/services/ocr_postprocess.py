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
        # Common products
        "suatuoiduongden": "sữa tươi đường đen",
        "yaourtdau": "yaourt đậu",
        "liptongo": "lipton go",
        "tralaivai": "trà lái vải",
        "milodam": "milo đá",
        # Common phrases
        "ngay": "ngày",
        "vao": "vào",
        "gira": "giờ ra",
        "dongia": "đơn giá",
        "soluong": "số lượng",
        "thanhtien": "thành tiền",
    }

    # Patterns to fix spacing issues
    SPACING_PATTERNS = [
        # Fix missing spaces before numbers
        (r"([a-zA-ZÀ-ỹ])(\d)", r"\1 \2"),
        (r"(\d)([a-zA-ZÀ-ỹ])", r"\1 \2"),
        # Fix missing spaces after colons
        (r":([a-zA-ZÀ-ỹ])", r": \1"),
        # Fix missing spaces before common words
        (r"([a-zA-ZÀ-ỹ])(Tong|Tien|VAT|SL|TT)", r"\1 \2"),
        # Fix missing spaces in common phrases
        (r"([a-zA-ZÀ-ỹ])(thanh|tien|khach|thira)", r"\1 \2"),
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
            # Case-insensitive replacement with word boundaries where appropriate
            # For multi-word phrases, use simple replacement
            if " " in wrong or len(wrong) > 10:
                # Simple replacement for phrases
                result = result.replace(wrong, correct)
                result = result.replace(wrong.lower(), correct)
                result = result.replace(wrong.upper(), correct)
            else:
                # Word boundary replacement for single words
                pattern = re.compile(r'\b' + re.escape(wrong) + r'\b', re.IGNORECASE)
                result = pattern.sub(correct, result)
                # Also try without word boundaries for cases where it's part of a larger word
                pattern_no_boundary = re.compile(re.escape(wrong), re.IGNORECASE)
                result = pattern_no_boundary.sub(correct, result)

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
            "GOVap": "GỐ VAP",
            "SOT.!": "SỐT.!",
            "n:B.5[A]": "Mã: B.5[A]",
            "achhang:": "Bán hàng:",
            "hungan:": "Thu ngân:",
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

        # Step 1: Fix common errors
        result = cls.fix_common_errors(text)

        # Step 2: Fix Vietnamese words
        result = cls.fix_vietnamese_words(result)

        # Step 3: Fix spacing
        result = cls.fix_spacing(result)

        return result

