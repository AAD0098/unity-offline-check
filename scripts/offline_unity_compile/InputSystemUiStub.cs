// The Input System's UI plug-in needs the uGUI package, which is not in the GameCI image. The rest of the
// package calls this one method, so it is stubbed. See generate_projects.py.
namespace UnityEngine.InputSystem.UI
{
    internal static class UISupport
    {
        public static void Initialize() { }
    }
}
