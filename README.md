# LuxeStore
an chatbot for Ecommerce Store


STEPS 1
export REPO="luxestore-repo"
export IMAGE_URI="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO}/api:v1"

gcloud artifacts repositories create $REPO \
  --repository-format=docker \
  --location=$REGION

Waiting for operation [projects/.../operations/3c528a66-536f-4ecd-86f3-6556308a6162] to complete...done.      
Created repository [luxestore-repo].

STEP 2
gcloud auth configure-docker ${REGION}-docker.pkg.dev
docker build -t $IMAGE_URI .
docker push $IMAGE_URI


STEP 3
Create the GKE Autopilot cluster & connect kubectl

gcloud container clusters create-auto $CLUSTER --region=$REGION
gcloud container clusters get-credentials $CLUSTER --region=$REGION


Create Kubernetes Secrets for your API keys
kubectl create secret generic luxestore-secrets \
  --from-literal=GOOGLE_API_KEY="your_new_gemini_api_key" \
  --from-literal=JINA_API_KEY="your_jina_api_key"

kubectl apply -f k8s/qdrant.yaml
kubectl apply -f k8s/app.yaml

kubectl get pods -w

# Seed Qdrant from inside the API pod
API_POD=$(kubectl get pod -l app=luxestore-api -o jsonpath="{.items[0].metadata.name}")
kubectl exec -it $API_POD -- sh -c "PYTHONPATH=src python -m app.seed"

# Get the external IP (wait until <pending> turns into an IP)
kubectl get service luxestore-api-service

kubectl get service luxestore-api-service
NAME                    TYPE           CLUSTER-IP     EXTERNAL-IP     PORT(S)        AGE
luxestore-api-service   LoadBalancer   xx.xxx.xxx.x   xx.xxx.xx.xxx   80:32512/TCP   111m


open: http://34.xxx.xx.xxx/docs