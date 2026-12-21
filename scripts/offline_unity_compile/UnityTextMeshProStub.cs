using UnityEngine;

namespace TMPro
{
    // Keep the text component API independent of the optional uGUI package.
    public abstract class TMP_Text : MonoBehaviour
    {
        public string text { get; set; }
        public float fontSize { get; set; }
        public Color color { get; set; }
        public bool richText { get; set; }
        public void SetText(string sourceText) { text = sourceText; }
        public void SetText(string sourceText, float arg0) { }
        public void SetText(string sourceText, float arg0, float arg1) { }
    }

    public class TextMeshPro : TMP_Text { }
    public class TextMeshProUGUI : TMP_Text { }
}
