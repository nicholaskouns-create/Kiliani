from pathlib import Path
import cairosvg
p=Path(__file__).resolve().parent
cairosvg.svg2png(url=str(p/'share-card.svg'),write_to=str(p/'share-card.png'),output_width=1200,output_height=630)
