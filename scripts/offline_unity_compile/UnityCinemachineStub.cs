using UnityEngine;

namespace Unity.Cinemachine
{
    public struct PrioritySettings
    {
        public bool Enabled;
        public int Value { get; set; }
        public static implicit operator int(PrioritySettings settings) => settings.Value;
        public static implicit operator PrioritySettings(int value) =>
            new PrioritySettings { Enabled = true, Value = value };
    }

    public abstract class CinemachineVirtualCameraBase : MonoBehaviour
    {
        public PrioritySettings Priority;
        public abstract Transform Follow { get; set; }
        public abstract Transform LookAt { get; set; }
    }

    public sealed class CinemachineCamera : CinemachineVirtualCameraBase
    {
        public override Transform Follow { get; set; }
        public override Transform LookAt { get; set; }
    }

    public class CinemachineBrain : MonoBehaviour
    {
        public Camera OutputCamera { get; }
        public bool IsBlending { get; }
    }
}
