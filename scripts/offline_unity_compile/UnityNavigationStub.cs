using UnityEngine;

namespace Unity.AI.Navigation
{
    public class NavMeshSurface : MonoBehaviour
    {
        public int agentTypeID { get; set; }
        public int defaultArea { get; set; }
        public LayerMask layerMask { get; set; }
        public void BuildNavMesh() { }
        public void AddData() { }
        public void RemoveData() { }
    }

    public class NavMeshModifier : MonoBehaviour
    {
        public bool overrideArea { get; set; }
        public int area { get; set; }
        public bool ignoreFromBuild { get; set; }
        public bool AffectsAgentType(int agentTypeID) => default;
    }

    public class NavMeshLink : MonoBehaviour
    {
        public int agentTypeID { get; set; }
        public Vector3 startPoint { get; set; }
        public Vector3 endPoint { get; set; }
        public float width { get; set; }
        public bool bidirectional { get; set; }
        public int area { get; set; }
        public void UpdateLink() { }
    }
}
