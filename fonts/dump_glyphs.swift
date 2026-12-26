// Writes glyph outlines as JSON, so SVG text needs no font at runtime.
// Usage: swift dump_glyphs.swift <font.ttf> <weight or 0> <out.json>
import CoreText
import Foundation

let unitsPerEm: CGFloat = 1000
let weightAxis = 0x7767_6874
let characters = (Array(32...126) + Array(160...383) + [0x2013, 0x2014, 0x2019, 0x201C, 0x201D, 0x2022, 0x2192, 0x2197])
    .map { String(UnicodeScalar(UInt32($0))!) }

func loadFont(path: String, weight: Double) -> CTFont {
    let url = URL(fileURLWithPath: path) as CFURL
    let descriptors = CTFontManagerCreateFontDescriptorsFromURL(url) as! [CTFontDescriptor]
    guard weight > 0 else { return CTFontCreateWithFontDescriptor(descriptors[0], unitsPerEm, nil) }
    let attributes = [kCTFontVariationAttribute: [weightAxis: weight]] as CFDictionary
    let varied = CTFontDescriptorCreateCopyWithAttributes(descriptors[0], attributes)
    return CTFontCreateWithFontDescriptor(varied, unitsPerEm, nil)
}

func svgPath(_ path: CGPath) -> String {
    var out = ""
    func add(_ command: String, _ points: [CGPoint]) {
        out += command + points.map { "\(Int($0.x.rounded())) \(Int(-$0.y.rounded()))" }.joined(separator: " ")
    }
    path.applyWithBlock { pointer in
        let e = pointer.pointee
        switch e.type {
        case .moveToPoint: add("M", [e.points[0]])
        case .addLineToPoint: add("L", [e.points[0]])
        case .addQuadCurveToPoint: add("Q", [e.points[0], e.points[1]])
        case .addCurveToPoint: add("C", [e.points[0], e.points[1], e.points[2]])
        case .closeSubpath: out += "Z"
        @unknown default: break
        }
    }
    return out
}

let arguments = CommandLine.arguments
let font = loadFont(path: arguments[1], weight: Double(arguments[2])!)
var table: [String: [String: Any]] = [:]
for character in characters {
    var units = Array(String(character).utf16)
    var glyphs = [CGGlyph](repeating: 0, count: units.count)
    guard CTFontGetGlyphsForCharacters(font, &units, &glyphs, units.count) else { continue }
    var advance = CGSize.zero
    CTFontGetAdvancesForGlyphs(font, .horizontal, &glyphs, &advance, 1)
    let outline = CTFontCreatePathForGlyph(font, glyphs[0], nil).map(svgPath) ?? ""
    table[String(character)] = ["w": Double(advance.width), "d": outline]
}
let data = try JSONSerialization.data(withJSONObject: table, options: [.sortedKeys])
try data.write(to: URL(fileURLWithPath: arguments[3]))
print("\(table.count) glyphs")
