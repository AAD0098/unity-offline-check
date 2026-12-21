using System.Collections.Generic;
using Unity.Mathematics;

namespace UnityEngine.Splines
{
    public struct BezierKnot
    {
        public float3 Position;
        public float3 TangentIn;
        public float3 TangentOut;
        public quaternion Rotation;

        public BezierKnot(float3 position) : this() { }
        public BezierKnot(float3 position, float3 tangentIn, float3 tangentOut) : this() { }
        public BezierKnot(float3 position, float3 tangentIn, float3 tangentOut, quaternion rotation) : this() { }
    }

    public interface ISpline : IReadOnlyList<BezierKnot>
    {
        bool Closed { get; }
        float GetLength();
    }

    public class Spline : ISpline
    {
        public bool Closed { get; set; }
        public int Count => default;
        public BezierKnot this[int index] { get => default; set { } }
        public void Add(BezierKnot item) { }
        public void Clear() { }
        public float GetLength() => default;
        public IEnumerator<BezierKnot> GetEnumerator() => default;
        System.Collections.IEnumerator System.Collections.IEnumerable.GetEnumerator() => GetEnumerator();
    }

    public sealed class SplineContainer : MonoBehaviour
    {
        public Spline Spline { get; set; }
        public IReadOnlyList<Spline> Splines { get; set; }
        public float CalculateLength() => default;
        public float3 EvaluatePosition(float t) => default;
        public float3 EvaluateTangent(float t) => default;
    }

    public static class SplineUtility
    {
        public static float3 EvaluatePosition<T>(this T spline, float t) where T : ISpline => default;
        public static float3 EvaluateTangent<T>(this T spline, float t) where T : ISpline => default;
    }
}
