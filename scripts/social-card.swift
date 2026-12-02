import AppKit

let image = NSImage(size: NSSize(width: 1200, height: 630))
image.lockFocus()
NSColor(calibratedRed: 0.09, green: 0.055, blue: 0.145, alpha: 1).setFill()
NSRect(x: 0, y: 0, width: 1200, height: 630).fill()
let pink = NSColor(calibratedRed: 0.773, green: 0.42, blue: 0.659, alpha: 1)
let orange = NSColor(calibratedRed: 1, green: 0.541, blue: 0.357, alpha: 1)
func text(_ string: String, _ x: CGFloat, _ y: CGFloat, _ size: CGFloat, _ color: NSColor) {
    (string as NSString).draw(at: NSPoint(x: x, y: y), withAttributes: [.font: NSFont.systemFont(ofSize: size, weight: .medium), .foregroundColor: color])
}
text("MeThere", 70, 520, 34, .white)
text("INDIVIDUAL INTELLIGENCE, REIMAGINED", 70, 447, 15, pink)
text("A model of you.", 65, 315, 73, .white)
text("A world of", 65, 225, 73, .white)
text("possibilities.", 65, 135, 73, pink)
text("Model the individual. Simulate the collective.", 70, 65, 18, .lightGray)
for i in 0..<1600 {
    let y = 1 - Double(i) / 1599 * 2
    let r = sqrt(1-y*y), theta = Double(i) * Double.pi * (3-sqrt(5))
    let x = cos(theta)*r, z = sin(theta)*r
    let color = pink.blended(withFraction: max(0,min(1,(x-y+0.5)/2)), of: orange)!
    color.withAlphaComponent(0.15+(z+1)/2*0.85).setFill()
    NSBezierPath(ovalIn: NSRect(x: 925+x*193, y: 320+y*193, width: 2.5, height: 2.5)).fill()
}
image.unlockFocus()
let bitmap = NSBitmapImageRep(data: image.tiffRepresentation!)!
try bitmap.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
