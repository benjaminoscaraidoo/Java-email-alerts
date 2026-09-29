"""Generate a PNG QR code for a Google Maps link, place, or address."""

import argparse
from pathlib import Path
from urllib.parse import urlencode, urlsplit


def location_url(location: str) -> str:
    location = location.strip()
    if not location:
        raise ValueError("Enter a Google Maps link, place name, or address.")
    if location.lower().startswith(("https://", "http://")):
        parsed = urlsplit(location)
        if not parsed.hostname:
            raise ValueError("The link must include a valid website address.")
        return location
    if "://" in location:
        raise ValueError("Use an https:// or http:// link.")
    return "https://www.google.com/maps/search/?" + urlencode(
        {"api": "1", "query": location}
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("location", nargs="?", help="Google Maps share link or address")
    parser.add_argument("-o", "--output", type=Path, default=Path("location_qr.png"),
                        help="Output PNG file (default: location_qr.png)")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing output file")
    args = parser.parse_args()

    try:
        location = args.location if args.location is not None else input(
            "Paste your Google Maps link or enter an address: "
        )
        url = location_url(location)
        if args.output.suffix.lower() != ".png":
            raise ValueError("The output filename must end in .png.")
        import qrcode
        from qrcode.exceptions import DataOverflowError

        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                           box_size=10, border=4)
        qr.add_data(url)
        try:
            qr.make(fit=True)
        except DataOverflowError:
            raise ValueError("This location is too long. Use a shorter Google Maps share link.") from None
        image = qr.make_image(fill_color="black", back_color="white")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("wb" if args.overwrite else "xb") as output:
            image.save(output, format="PNG")
    except ModuleNotFoundError:
        parser.exit(1, 'Install the dependency first: python -m pip install "qrcode[pil]"\n')
    except FileExistsError:
        parser.exit(1, f"File already exists: {args.output}. Choose another name or use --overwrite.\n")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "\nCancelled.\n")

    print(f"QR code saved to: {args.output.resolve()}")
    print(f"Location: {url}")
    print("Scan the image with your phone camera to open the location.")


if __name__ == "__main__":
    main()
