using UnityEngine.ResourceManagement.AsyncOperations;

namespace UnityEngine.AddressableAssets
{
    public static class Addressables
    {
        public static AsyncOperationHandle<T> LoadAssetAsync<T>(object key) => default;
        public static AsyncOperationHandle<GameObject> InstantiateAsync(object key,
            Transform parent = null, bool instantiateInWorldSpace = false, bool trackHandle = true) => default;
        public static void Release<T>(AsyncOperationHandle<T> handle) { }
        public static void Release<T>(T obj) { }
        public static bool ReleaseInstance(GameObject instance) => false;
    }

    public class AssetReference
    {
        public AssetReference() { }
        public AssetReference(string guid) { }
        public string AssetGUID { get; }
        public virtual AsyncOperationHandle<T> LoadAssetAsync<T>() => default;
        public virtual void ReleaseAsset() { }
    }
}
