from flags import *
from process import *


def main():
    args = parse_args()
    
    print(f"Processing {args.input_file} -> {args.output}")

    greens = np.arange(20,255, 20)
    reds = np.arange(20,255, 20)
    if args.green is not None:
        greens = [args.green]
    if args.red is not None:
        reds = [args.red]

    print(f"Red thresh {reds}, Green thresh {greens}")


    for g in greens:
        for r in reds:
            Analysis(args.input_file, args.output, r, g, clear=args.clear, size_filter=args.sizefilter, single_cell=args.single)



    

if __name__ == "__main__":
    main()