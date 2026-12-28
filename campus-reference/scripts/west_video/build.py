"""Blender 5.3.1, run on the vref-12df96ad backup only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import model
import residences
import street
import dining
import north_block
north_block.annex()
import commercial
import parked
import landscape
import crossing
import avenue
import lin_stair
import turnaround
import storefront
import span
import row_north
import field_edge
import lake_vegetation
import rim
import lake_turn
model.save_file()

