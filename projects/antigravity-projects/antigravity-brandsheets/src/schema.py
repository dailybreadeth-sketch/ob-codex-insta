import pydantic
from typing import Optional, List

class BrandCore(pydantic.BaseModel):
    mission: str
    vision: str
    core_values: List[str]

class LogoGuide(pydantic.BaseModel):
    shape: Optional[str] = None
    clear_space: Optional[str] = None

class ColorPalette(pydantic.BaseModel):
    primary_colors: List[str]
    secondary_colors: List[str]

class Typography(pydantic.BaseModel):
    english_font: Optional[str] = None
    korean_font: Optional[str] = None

class ToneAndManner(pydantic.BaseModel):
    style: str
    use_words: List[str]
    avoid_words: List[str]

class BrandSheet(pydantic.BaseModel):
    brand_core: BrandCore
    persona_and_target: str
    tone_and_manner: ToneAndManner
    logo_guide: Optional[LogoGuide] = None
    color_palette: Optional[ColorPalette] = None
    typography: Optional[Typography] = None
