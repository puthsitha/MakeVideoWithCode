import AppKit
import CoreText
import Foundation

// Usage:
// khmer_text_render_flex <text> <fontSize> <maxWidth> <hexColor> <outPath> [align] [shadow] [fontName] [strokeWidth] [strokeHex]
guard CommandLine.arguments.count >= 6 else {
    fputs("Usage: khmer_text_render_flex <text> <fontSize> <maxWidth> <hexColor> <outPath> [align] [shadow] [fontName] [strokeWidth] [strokeHex]\n", stderr)
    exit(1)
}

// Register bundled project fonts (e.g. assets/fonts/Battambang-*.ttf) so AppKit shapes them natively
func registerBundledFonts() {
    let fm = FileManager.default
    let candidates = [
        URL(fileURLWithPath: fm.currentDirectoryPath).appendingPathComponent("assets/fonts"),
        URL(fileURLWithPath: CommandLine.arguments[0]).deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("assets/fonts"),
    ]
    for dir in candidates {
        if let files = try? fm.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) {
            for f in files where f.pathExtension.lowercased() == "ttf" || f.pathExtension.lowercased() == "otf" {
                CTFontManagerRegisterFontsForURL(f as CFURL, .process, nil)
            }
        }
    }
}

registerBundledFonts()

let text = CommandLine.arguments[1].replacingOccurrences(of: "\\n", with: "\n")
let fontSize = CGFloat(Double(CommandLine.arguments[2]) ?? 44.0)
let maxWidth = CGFloat(Double(CommandLine.arguments[3]) ?? 1200.0)
let hexColor = CommandLine.arguments[4].trimmingCharacters(in: CharacterSet(charactersIn: "#"))
let outPath = CommandLine.arguments[5]
let alignArg = CommandLine.arguments.count >= 7 ? CommandLine.arguments[6].lowercased() : "left"
let shadowArg = CommandLine.arguments.count >= 8 ? CommandLine.arguments[7] : "0"
let fontNameArg = CommandLine.arguments.count >= 9 ? CommandLine.arguments[8] : "Battambang-Bold"
let strokeWidth = CommandLine.arguments.count >= 10 ? CGFloat(Double(CommandLine.arguments[9]) ?? 0.0) : 0.0
let strokeHex = CommandLine.arguments.count >= 11 ? CommandLine.arguments[10].trimmingCharacters(in: CharacterSet(charactersIn: "#")) : "000000"

func colorFromHex(_ hex: String) -> NSColor {
    var rgb: UInt64 = 0
    Scanner(string: hex).scanHexInt64(&rgb)
    let r = CGFloat((rgb >> 16) & 0xFF) / 255.0
    let g = CGFloat((rgb >> 8) & 0xFF) / 255.0
    let b = CGFloat(rgb & 0xFF) / 255.0
    return NSColor(calibratedRed: r, green: g, blue: b, alpha: 1.0)
}

func resolveFont(_ name: String, size: CGFloat) -> NSFont {
    if let f = NSFont(name: name, size: size) {
        return f
    }
    // Try family match via NSFontManager (e.g. Battambang Bold / Black / Regular)
    let lower = name.lowercased()
    if lower.contains("battambang") {
        let weight: Int = lower.contains("black") ? 11 : (lower.contains("bold") ? 9 : 5)
        if let f = NSFontManager.shared.font(withFamily: "Battambang", traits: weight >= 9 ? .boldFontMask : [], weight: weight, size: size) {
            return f
        }
    }
    return NSFont(name: "Battambang-Bold", size: size)
        ?? NSFont(name: "Battambang", size: size)
        ?? NSFont(name: "KhmerMN-Bold", size: size)
        ?? NSFont.boldSystemFont(ofSize: size)
}

let font = resolveFont(fontNameArg, size: fontSize)

let para = NSMutableParagraphStyle()
switch alignArg {
case "center":
    para.alignment = .center
case "right":
    para.alignment = .right
default:
    para.alignment = .left
}
para.lineSpacing = fontSize * 0.24
para.lineBreakMode = .byWordWrapping

var attrs: [NSAttributedString.Key: Any] = [
    .font: font,
    .foregroundColor: colorFromHex(hexColor),
    .paragraphStyle: para,
]

if shadowArg == "1" {
    let shadow = NSShadow()
    shadow.shadowColor = NSColor(calibratedWhite: 0.0, alpha: 0.88)
    shadow.shadowOffset = NSSize(width: 0, height: -4)
    shadow.shadowBlurRadius = 12.0
    attrs[.shadow] = shadow
}

if strokeWidth != 0.0 {
    attrs[.strokeWidth] = strokeWidth
    attrs[.strokeColor] = colorFromHex(strokeHex)
}

let attrStr = NSAttributedString(string: text, attributes: attrs)
let padX: CGFloat = max(22.0, fontSize * 0.40)
let padTop: CGFloat = max(24.0, fontSize * 0.52)
let padBot: CGFloat = max(28.0, fontSize * 0.62)

let measureRect = attrStr.boundingRect(
    with: NSSize(width: max(60.0, maxWidth - padX * 2), height: 4000),
    options: [.usesLineFragmentOrigin, .usesFontLeading]
)

let imgW = max(64, Int(ceil(measureRect.width + padX * 2)))
let imgH = max(64, Int(ceil(measureRect.height + padTop + padBot)))

guard let rep = NSBitmapImageRep(
    bitmapDataPlanes: nil,
    pixelsWide: imgW,
    pixelsHigh: imgH,
    bitsPerSample: 8,
    samplesPerPixel: 4,
    hasAlpha: true,
    isPlanar: false,
    colorSpaceName: .deviceRGB,
    bytesPerRow: 0,
    bitsPerPixel: 0
) else {
    fputs("Failed to create bitmap\n", stderr)
    exit(2)
}

NSGraphicsContext.saveGraphicsState()
if let ctx = NSGraphicsContext(bitmapImageRep: rep) {
    NSGraphicsContext.current = ctx
    NSColor.clear.setFill()
    NSRect(x: 0, y: 0, width: imgW, height: imgH).fill()

    let drawRect = NSRect(
        x: padX,
        y: padBot * 0.72,
        width: CGFloat(imgW) - padX * 2,
        height: CGFloat(imgH) - (padTop * 0.5 + padBot * 0.72)
    )
    attrStr.draw(with: drawRect, options: [.usesLineFragmentOrigin, .usesFontLeading])
}
NSGraphicsContext.restoreGraphicsState()

guard let pngData = rep.representation(using: .png, properties: [:]) else {
    fputs("Failed to encode PNG\n", stderr)
    exit(3)
}

try pngData.write(to: URL(fileURLWithPath: outPath))
print("OK \(imgW)x\(imgH) font=\(font.fontName)")
