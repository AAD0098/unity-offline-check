// Compile-time surface only. No transport, replication or RPC dispatch.
using System;
using UnityEngine;

namespace Unity.Netcode
{
    public abstract class NetworkBehaviour : MonoBehaviour
    {
        public NetworkManager NetworkManager => Unity.Netcode.NetworkManager.Singleton;
        public ulong OwnerClientId { get; }
        public bool IsOwner { get; }
        public bool IsSpawned { get; }
        public bool IsServer { get; }
        public bool IsClient { get; }
        public bool IsHost { get; }
        public virtual void OnNetworkSpawn() { }
        public virtual void OnNetworkDespawn() { }
    }

    public class NetworkManager : MonoBehaviour
    {
        public static NetworkManager Singleton { get; }
        public ulong LocalClientId { get; }
        public bool IsServer { get; }
        public bool IsClient { get; }
        public bool IsHost { get; }
        public bool StartServer() => false;
        public bool StartClient() => false;
        public bool StartHost() => false;
        public void Shutdown(bool discardMessageQueue = false) { }
    }

    public enum NetworkVariableReadPermission { Everyone, Owner }
    public enum NetworkVariableWritePermission { Server, Owner }

    public class NetworkVariable<T>
    {
        public delegate void OnValueChangedDelegate(T previousValue, T newValue);
        public OnValueChangedDelegate OnValueChanged;
        public virtual T Value { get; set; }

        public NetworkVariable(T value = default,
            NetworkVariableReadPermission readPerm = NetworkVariableReadPermission.Everyone,
            NetworkVariableWritePermission writePerm = NetworkVariableWritePermission.Server)
        {
            Value = value;
        }
    }

    public enum SendTo
    {
        Owner, NotOwner, Server, NotServer, Me, NotMe, Everyone,
        ClientsAndHost, Authority, NotAuthority, SpecifiedInParams
    }

    [AttributeUsage(AttributeTargets.Method)]
    public class RpcAttribute : Attribute
    {
        public bool RequireOwnership;
        public RpcAttribute(SendTo target) { }
    }

    public class ServerRpcAttribute : RpcAttribute
    {
        public ServerRpcAttribute() : base(SendTo.Server) { }
    }

    public class ClientRpcAttribute : RpcAttribute
    {
        public ClientRpcAttribute() : base(SendTo.NotServer) { }
    }
}
