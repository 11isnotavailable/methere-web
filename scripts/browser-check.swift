// macOS-only browser QA using the system WebKit engine; no external dependencies.
import AppKit
import WebKit

let app = NSApplication.shared
app.setActivationPolicy(.prohibited)
let width = Double(CommandLine.arguments[1])!
let height = Double(CommandLine.arguments[2])!
let url = URL(string: CommandLine.arguments[3])!
let output = CommandLine.arguments[4]
let web = WKWebView(frame: NSRect(x: 0, y: 0, width: width, height: height))
let window = NSWindow(contentRect: web.frame, styleMask: [.borderless], backing: .buffered, defer: false)
window.contentView = web
class Delegate: NSObject, WKNavigationDelegate {
    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        DispatchQueue.main.asyncAfter(deadline: .now() + 2) {
            let script = """
            (()=>{
              // Offscreen WebKit does not advance CSS transition clocks. Freeze at final styles for snapshots.
              const freeze=document.createElement('style');freeze.textContent='*,*::before,*::after{transition:none!important;animation:none!important}';document.head.append(freeze);
              const errors=[];
              if(document.documentElement.scrollWidth>innerWidth) errors.push('Horizontal overflow');
              if(document.querySelectorAll('h1').length!==1) errors.push('Heading hierarchy');
              const btn=document.querySelector('[data-profile="1"]');
              if(btn){btn.click();if(document.querySelector('[data-probability="1"]').textContent!=='68%')errors.push('Profile interaction');document.querySelector('[data-profile="0"]').click();}
              const menu=document.querySelector('.menu-toggle');
              if(innerWidth<=800){menu.click();if(document.querySelector('#mobile-nav').hidden)errors.push('Menu open');document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}));if(!document.querySelector('#mobile-nav').hidden)errors.push('Menu close');}
              const canvas=document.querySelector('#field-canvas');
              if(canvas&&!canvas.parentElement.classList.contains('canvas-ready'))errors.push('Canvas unavailable');
              const button=document.querySelector('.hero-actions .button');
              const style=button?getComputedStyle(button):null;
              if(style&&style.backgroundColor==='rgba(0, 0, 0, 0)')errors.push('Invisible CTA background');
              return JSON.stringify({title:document.title,width:innerWidth,scrollWidth:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,buttonStyle:style?{background:style.backgroundColor,color:style.color,opacity:style.opacity,display:style.display}:null,errors});
            })()
            """
            webView.evaluateJavaScript(script) { result, error in
                if let error = error { print("JS ERROR: \(error)"); exit(1) }
                print(result ?? "No result")
                if let value = result as? String, let data = value.data(using: .utf8), let object = try? JSONSerialization.jsonObject(with: data) as? [String:Any], let errors = object["errors"] as? [String], !errors.isEmpty { exit(1) }
                let config = WKSnapshotConfiguration()
                webView.takeSnapshot(with: config) { image, error in
                    if let image = image, let tiff = image.tiffRepresentation, let bitmap = NSBitmapImageRep(data:tiff), let data=bitmap.representation(using:.png,properties:[:]) {
                        do { try data.write(to:URL(fileURLWithPath:output)); print("Screenshot: \(output)") } catch { print(error); exit(1) }
                    } else { print("Snapshot error: \(String(describing:error))"); exit(1) }
                    exit(0)
                }
            }
        }
    }
    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {print(error);exit(1)}
}
let delegate = Delegate()
web.navigationDelegate = delegate
web.load(URLRequest(url:url))
DispatchQueue.main.asyncAfter(deadline:.now()+30){print("Browser QA timed out");exit(1)}
app.run()
