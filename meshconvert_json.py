import sys
import json
from math import cos, sin, radians, atan

# creates a combined json file from multiple dumps

# Usage:
#   -f  file.json
#   -s  size (widthxheight)
#   -r  refresh rate in Hz
#   -o  output file
#
#   -s and -r can be specified multiple times per input file if the same mesh can be used for multiple modes

if len(sys.argv) < 2:
    print(f"""Usage: {sys.argv[0]} <options>

Options are:
    -s\tsize (widthxheight)
    -r\trefresh rate in Hz
    -f\tinput file
    -o\toutput file

Options are specified in a way similar to ffmpeg, before the relevant input file is specified.
The Options -s and -r can be specified multiple times per file, and multiple files can be specified in total.
          
Example: {sys.argv[0]} -s 2560x1440 -s 3840x2160 -r 90 -r 72 -f dump.json -s 2160x1440 -r 110 -f dump2.json -o out.json
    This will use the meshes in dump.json for the resolutions 2560x1440 and 3840x2160 at the refresh rates 90Hz and 72Hz, 
    and the ones in dump2.json for 2160x1440 at 110Hz. The results will be written to out.json""")
    exit(1)

stride = 0xc
floats_per_vtx = 8
mesh_steps_u = 65
mesh_steps_v = 65

#matrices = [[0, -1, 1, 0], [0, 1, -1, 0]]
matrices = [[0, 1, -1, 0], [0, -1, 1, 0]]
#matrices = [[1, 0, 0, 1], [1, 0, 0, 1]]

def rotmat(vec : tuple, mat : list) -> tuple:
    vec = (vec[0]*2 - 1, vec[1]*2 - 1)
    ovec = (mat[0] * vec[0] + mat[1] * vec[1], mat[2] * vec[0] + mat[3] * vec[1])
    return ((ovec[0]+1)/2, (ovec[1]+1)/2)

def rot(vec : tuple, angle : float) -> tuple:
    rmat = ((cos(angle), sin(angle)),(sin(angle), cos(angle)))
    ovec = (rmat[0][0] * vec[0] + rmat[0][1] * vec[1], rmat[1][0] * vec[0] + rmat[1][1] * vec[1])
    return ovec

def getAtPos(mesh : list, pos : tuple):
    u = int(pos[0]*(mesh_steps_u-1))
    v = int(pos[1]*(mesh_steps_v-1))
    idx = v*mesh_steps_u + u
    #print(f"u {u} v {v} idx {idx}")
    return mesh[idx*stride:(idx+1)*stride]

def getNodeForFile(path):
    node = {}
    with open(path) as f:
        dat = json.load(f)

        ipds = list(dat.keys())

        for idx in range(len(ipds)):
            meshout = [{},{}]
            mesh = dat[ipds[idx]]
            vertex_count = 0
            #print(f"float pimax_mesh_{idx}[] = {{")
            mul = 1
            vidx = 0
            for view in mesh:
                meshout[vidx]["fov"] = [-atan(view["fovtan"][2]), atan(view["fovtan"][3]), atan(view["fovtan"][0]), -atan(view["fovtan"][1])]
                pointsout = []
                view = view["points"]
                for coord in range(0,len(view), stride):
                    #for x in range(floats_per_vtx):
                    #p = rot((view[coord], view[coord+1]), radians(90))
                    p = (view[coord], view[coord+1])
                    pointsout.append(p[0])
                    pointsout.append(p[1])
                    #print(f"{p[0]}, ", end="")
                    #print(f"{p[1]}, ", end="")
                    point = getAtPos(view, rotmat(p, matrices[vidx]))
                    r = rotmat((view[coord+2], view[coord+3]), matrices[vidx])
                    r = point[2:4]
                    #print(f"{r[0]}, ", end="")
                    #print(f"{r[1]}, ", end="")
                    pointsout.append(r[0])
                    pointsout.append(r[1])
                    g = rotmat((view[coord+4], view[coord+5]), matrices[vidx])
                    g = point[4:6]
                    #print(f"{g[0]}, ", end="")
                    #print(f"{g[1]}, ", end="")
                    pointsout.append(g[0])
                    pointsout.append(g[1])
                    b = rotmat((view[coord+6], view[coord+7]), matrices[vidx])
                    b = point[6:8]
                    #print(f"{b[0]}, ", end="")
                    #print(f"{b[1]}, ", end="")
                    pointsout.append(b[0])
                    pointsout.append(b[1])
                    vertex_count += 1
                    #print()
                meshout[vidx]["points"] = pointsout
                #print()
                #mul *= -1
                vidx += 1
            node[ipds[idx]] = meshout

    #
    #   struct pimax_mesh_info{
    #       float ipd;
    #       float* mesh;
    #   };
    #
    #

        #print("struct pimax_mesh_info pimax_distortion_meshes[] = {")
        #for idx in range(len(ipds)):
        #    print(f"{{{ipds[idx]}, pimax_mesh_{idx}, {{ {{{-atan(dat[ipds[idx]][0]['fovtan'][2])}, {atan(dat[ipds[idx]][0]['fovtan'][3])}, {atan(dat[ipds[idx]][0]['fovtan'][0])}, {-atan(dat[ipds[idx]][0]['fovtan'][1])}}}, {{{-atan(dat[ipds[idx]][1]['fovtan'][2])}, {atan(dat[ipds[idx]][1]['fovtan'][3])}, {atan(dat[ipds[idx]][1]['fovtan'][0])}, {-atan(dat[ipds[idx]][1]['fovtan'][1])}}} }} }}, ", end="")
        #print("};")
#
        #print(f"#define PIMAX_MESH_COUNT {len(ipds)}", file=sys.stderr)
        #print("extern struct pimax_mesh_info pimax_distortion_meshes[];", file=sys.stderr)
    return node

# terrible argument parsing
# it might be possible to use argparse for this too
args = sys.argv[1:]
argIdx = 0

output = []

currentResolutions = []
currentRefreshRates = []
outPath = None
while argIdx < len(args):
    
    if args[argIdx] == "-f":
        if len(currentResolutions) == 0:
            print(f"Warning: No resolutions specified for file {args[argIdx + 1]}", file=sys.stderr)
        if len(currentRefreshRates) == 0:
            print(f"Warning: No refresh rates specified for file {args[argIdx + 1]}", file=sys.stderr)
        
        out_obj = {
            "resolutions" : currentResolutions,
            "refresh_rates" : currentRefreshRates
        }
        out_obj["meshes"] = getNodeForFile(args[argIdx + 1])
        output.append(out_obj)
            
        currentResolutions = []
        currentRefreshRates = []
        argIdx += 2
        continue

    if args[argIdx] == "-s":
        size = args[argIdx + 1].split("x")
        if len(size) != 2:
            print(f"Invalid size argument \"{args[argIdx + 1]}\": Expected format <width>x<height>", file=sys.stderr)
            sys.exit(1)
        width = int(size[0])
        height = int(size[1])
        currentResolutions.append({"width" : width, "height" : height})
        argIdx += 2
        continue

    if args[argIdx] == "-r":
        refrate = int(args[argIdx + 1])
        currentRefreshRates.append(refrate)
        argIdx += 2
        continue

    if args[argIdx] == "-o":
        if outPath is not None:
            print("Multiple output files specified! Will only use the last one!", file=sys.stderr)
        outPath = args[argIdx + 1]
        argIdx += 2
        continue

    print(f"Unknown argument \"{args[argIdx]}\"", file=sys.stderr)
    sys.exit(1)

if outPath is None:
    print(f"Error: No output file specified!", file=sys.stderr)
else:
    with open(outPath, 'w+') as f:
        json.dump(output, f)
#print(output)

#node = getNodeForFile(sys.argv[1])
#with open("out.json", 'w+') as f:
#    json.dump(node, f)
    

