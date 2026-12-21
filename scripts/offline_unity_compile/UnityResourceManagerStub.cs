using System;
using System.Collections;
using System.Threading.Tasks;

namespace UnityEngine.ResourceManagement.AsyncOperations
{
    public enum AsyncOperationStatus { None, Succeeded, Failed }

    // Compile-time handle for callbacks, await handle.Task and yield return.
    public struct AsyncOperationHandle<T> : IEnumerator
    {
        public T Result => default;
        public bool IsDone => false;
        public AsyncOperationStatus Status => AsyncOperationStatus.None;
        public Task<T> Task => default;
        public event Action<AsyncOperationHandle<T>> Completed { add { } remove { } }
        public bool IsValid() => false;
        public T WaitForCompletion() => default;
        object IEnumerator.Current => null;
        bool IEnumerator.MoveNext() => false;
        void IEnumerator.Reset() { }
    }
}
