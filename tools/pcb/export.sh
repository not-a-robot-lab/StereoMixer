# Writes the Gerber and drill files
cd "$(dirname "$0")/../../hardware" && G=$(mktemp -d) && K=kicad/mix-channel_pcb.kicad_pcb && mkdir -p gerbers && true
kicad-cli pcb export gerbers $K -o $G/ --layers F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,B.Paste,Edge.Cuts --subtract-soldermask >/dev/null
kicad-cli pcb export drill $K -o $G/ --excellon-separate-th --excellon-units mm --excellon-oval-format route >/dev/null
python3 -c "
import zipfile,glob,os
z=zipfile.ZipFile('gerbers/mix-channel_gerbers.zip','w',zipfile.ZIP_DEFLATED)
[z.write(f,os.path.basename(f)) for f in sorted(glob.glob('$G/*'))];print(z.namelist())"
rm -f kicad/*.kicad_prl
