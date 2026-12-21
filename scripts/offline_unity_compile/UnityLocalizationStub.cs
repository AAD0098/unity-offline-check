using UnityEngine.Localization.Tables;

namespace UnityEngine.Localization.Tables
{
    public struct TableReference
    {
        public string TableCollectionName => default;
        public static implicit operator TableReference(string name) => default;
    }

    public struct TableEntryReference
    {
        public string Key => default;
        public static implicit operator TableEntryReference(string key) => default;
        public static implicit operator TableEntryReference(long id) => default;
    }
}

namespace UnityEngine.Localization
{
    public class Locale : ScriptableObject { }

    public class LocalizedString
    {
        public LocalizedString() { }
        public LocalizedString(TableReference tableReference, TableEntryReference entryReference) { }
        public TableReference TableReference { get; set; }
        public TableEntryReference TableEntryReference { get; set; }
        public delegate void ChangeHandler(string value);
        public event ChangeHandler StringChanged { add { } remove { } }
        public string GetLocalizedString(params object[] arguments) => default;
        public bool RefreshString() => default;
    }
}

namespace UnityEngine.Localization.Settings
{
    public class LocalizationSettings : ScriptableObject
    {
        public static Locale SelectedLocale { get; set; }
        public static event System.Action<Locale> SelectedLocaleChanged { add { } remove { } }
    }
}
