from flags import *
from process import *


def main():
    args = parse_args()
    
    print(f"Processing {args.input_file} -> {args.output}")

    Analysis(args.input_file, args.output, args.red, args.green, clear=args.clear, size_filter=args.sizefilter, single_cell=args.single)



    

if __name__ == "__main__":
    main()